package com.thesis.virtualthreadsdemo;

import com.thesis.virtualthreadsdemo.service.PaymentService;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.AutoConfigureMockMvc;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.test.web.servlet.MockMvc;

import java.util.List;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.Executors;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicInteger;

import static org.assertj.core.api.Assertions.assertThat;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.content;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

@SpringBootTest
@AutoConfigureMockMvc
class ApplicationBehaviorTests {

    @Autowired
    private MockMvc mockMvc;

    @Autowired
    private PaymentService paymentService;

    @Autowired
    private org.springframework.jdbc.core.JdbcTemplate jdbcTemplate;

    @Test
    void smokeEndpointsReturnExpectedResponses() throws Exception {
        mockMvc.perform(get("/orders"))
                .andExpect(status().isOk())
                .andExpect(content().contentTypeCompatibleWith("application/json"));

        mockMvc.perform(post("/payments").param("orderId", "smoke-order"))
                .andExpect(status().isOk())
                .andExpect(content().string("Payment processed for order: smoke-order"));

        mockMvc.perform(get("/products"))
                .andExpect(status().isOk())
                .andExpect(content().contentTypeCompatibleWith("application/json"));

        mockMvc.perform(get("/cpu"))
                .andExpect(status().isOk())
                .andExpect(content().string(org.hamcrest.Matchers.startsWith("CPU checksum:")));
    }

    @Test
    void nativeEndpointIsDisabledByDefault() throws Exception {
        mockMvc.perform(get("/native"))
                .andExpect(status().isNotFound());
    }

    @Test
    void ordersReturnsSeededRowsWhenHoldingConnectionDuringDelay() {
        com.thesis.virtualthreadsdemo.service.OrderService service =
                new com.thesis.virtualthreadsdemo.service.OrderService(jdbcTemplate, true);
        List<java.util.Map<String, Object>> orders = service.getOrders();
        assertThat(orders).hasSize(5);
    }

    @Test
    void concurrentPaymentsPreserveEachOrderIdAndSerializeCriticalSection() throws Exception {
        int requestCount = 4;
        CountDownLatch ready = new CountDownLatch(requestCount);
        CountDownLatch start = new CountDownLatch(1);
        AtomicInteger completed = new AtomicInteger();

        try (var executor = Executors.newFixedThreadPool(requestCount)) {
            List<? extends java.util.concurrent.Future<String>> results = java.util.stream.IntStream.range(0, requestCount)
                    .mapToObj(index -> executor.submit(() -> {
                        ready.countDown();
                        assertThat(start.await(5, TimeUnit.SECONDS)).isTrue();
                        String orderId = "concurrent-order-" + index;
                        String response = paymentService.processPayment(orderId);
                        completed.incrementAndGet();
                        return response;
                    }))
                    .toList();

            assertThat(ready.await(5, TimeUnit.SECONDS)).isTrue();
            long startNanos = System.nanoTime();
            start.countDown();
            List<String> responses = results.stream().map(this::getResult).toList();
            long elapsedMillis = TimeUnit.NANOSECONDS.toMillis(System.nanoTime() - startNanos);

            assertThat(completed).hasValue(requestCount);
            assertThat(responses).containsExactlyInAnyOrder(
                    "Payment processed for order: concurrent-order-0",
                    "Payment processed for order: concurrent-order-1",
                    "Payment processed for order: concurrent-order-2",
                    "Payment processed for order: concurrent-order-3");
            assertThat(elapsedMillis).isGreaterThanOrEqualTo((requestCount * 500L) - 250L);
        }
    }

    @Test
    void allPaymentLockModesEnforceExpectedConcurrencyContract() throws Exception {
        List<String> serializedModes = List.of(
                "synchronized",
                "reentrant-lock",
                "fair-reentrant-lock",
                "semaphore",
                "fair-semaphore");

        for (String mode : serializedModes) {
            ConcurrencyStats stats = runConcurrentPaymentsWithProbe(mode, 3);
            assertThat(stats.maxConcurrent())
                    .as("Serialized lock mode %s must admit at most 1 concurrent execution in critical section", mode)
                    .isEqualTo(1);
            assertThat(stats.elapsedMillis())
                    .as("Serialized lock mode %s should enforce mutual exclusion across 3x500ms calls", mode)
                    .isGreaterThanOrEqualTo(1350L);
        }

        ConcurrencyStats diagnosticStats = runConcurrentPaymentsWithProbe("none", 3);
        assertThat(diagnosticStats.maxConcurrent())
                .as("Diagnostic no-lock mode should allow concurrent execution inside critical section")
                .isGreaterThan(1);
        assertThat(diagnosticStats.elapsedMillis())
                .as("Diagnostic no-lock mode should execute concurrently without mutual exclusion")
                .isLessThan(1000L);
    }

    @Test
    void invalidLockModeIsRejectedExplicitly() {
        org.assertj.core.api.Assertions.assertThatThrownBy(() -> new PaymentService("invalid-mode"))
                .isInstanceOf(IllegalArgumentException.class)
                .hasMessageContaining("demo.payment.lock-mode");
    }

    @Autowired
    private javax.sql.DataSource dataSource;

    @Test
    void orderServiceClearsThreadLocalContextEvenWhenQueryFails() throws Exception {
        java.lang.reflect.Field field =
                com.thesis.virtualthreadsdemo.service.OrderService.class.getDeclaredField("REQUEST_CONTEXT");
        field.setAccessible(true);
        @SuppressWarnings("unchecked")
        ThreadLocal<String> requestContext = (ThreadLocal<String>) field.get(null);
        requestContext.remove();

        java.util.concurrent.atomic.AtomicBoolean checkedOut = new java.util.concurrent.atomic.AtomicBoolean(false);
        java.util.concurrent.atomic.AtomicBoolean connectionClosed = new java.util.concurrent.atomic.AtomicBoolean(false);
        javax.sql.DataSource failingAfterCheckoutDataSource = new org.springframework.jdbc.datasource.DelegatingDataSource(dataSource) {
            @Override
            public java.sql.Connection getConnection() throws java.sql.SQLException {
                java.sql.Connection realConn = super.getConnection();
                checkedOut.set(true);
                return (java.sql.Connection) java.lang.reflect.Proxy.newProxyInstance(
                        java.sql.Connection.class.getClassLoader(),
                        new Class<?>[]{java.sql.Connection.class},
                        (proxy, method, args) -> {
                            if ("prepareStatement".equals(method.getName()) || "createStatement".equals(method.getName())) {
                                throw new java.sql.SQLException("Simulated SQL query failure after JDBC checkout");
                            }
                            if ("close".equals(method.getName())) {
                                connectionClosed.set(true);
                            }
                            return method.invoke(realConn, args);
                        });
            }
        };

        com.thesis.virtualthreadsdemo.service.OrderService failingService =
                new com.thesis.virtualthreadsdemo.service.OrderService(
                        new org.springframework.jdbc.core.JdbcTemplate(failingAfterCheckoutDataSource), true);

        org.assertj.core.api.Assertions.assertThatThrownBy(failingService::getOrders)
                .isInstanceOf(org.springframework.dao.DataAccessException.class)
                .hasMessageContaining("Simulated SQL query failure after JDBC checkout");
        assertThat(checkedOut).isTrue();
        assertThat(connectionClosed).isTrue();
        assertThat(requestContext.get())
                .as("REQUEST_CONTEXT ThreadLocal must be removed in finally block on SQL failure")
                .isNull();
    }

    @Test
    void interruptedWaitDoesNotLeakLockOrFailSubsequentCall() throws Exception {
        PaymentService service = new PaymentService("reentrant-lock");
        CountDownLatch entered = new CountDownLatch(1);
        CountDownLatch waiterQueued = new CountDownLatch(1);
        java.util.concurrent.atomic.AtomicReference<Throwable> waiterError = new java.util.concurrent.atomic.AtomicReference<>();
        java.util.concurrent.atomic.AtomicBoolean interruptedPreserved = new java.util.concurrent.atomic.AtomicBoolean(false);
        PaymentService probeService = new PaymentService("reentrant-lock") {
            @Override
            protected void simulatePaymentCall() {
                entered.countDown();
                super.simulatePaymentCall();
            }
        };

        Thread holder = Thread.ofVirtual().start(() -> probeService.processPayment("hold"));
        assertThat(entered.await(5, TimeUnit.SECONDS)).isTrue();
        Thread waiter = Thread.ofVirtual().start(() -> {
            try {
                waiterQueued.countDown();
                Thread.currentThread().interrupt();
                String out = probeService.processPayment("interrupted-caller");
                assertThat(out).isEqualTo("Payment processed for order: interrupted-caller");
                interruptedPreserved.set(Thread.currentThread().isInterrupted());
            } catch (Throwable t) {
                waiterError.set(t);
            }
        });
        assertThat(waiterQueued.await(5, TimeUnit.SECONDS)).isTrue();
        assertThat(holder.join(java.time.Duration.ofSeconds(5))).isTrue();
        assertThat(waiter.join(java.time.Duration.ofSeconds(5))).isTrue();
        assertThat(waiterError.get()).isNull();
        assertThat(interruptedPreserved).isTrue();

        try (var verifierPool = Executors.newSingleThreadExecutor()) {
            String followUp = verifierPool.submit(() -> probeService.processPayment("follow-up"))
                    .get(5, TimeUnit.SECONDS);
            assertThat(followUp).isEqualTo("Payment processed for order: follow-up");
        }
        assertThat(service.processPayment("clean-instance"))
                .isEqualTo("Payment processed for order: clean-instance");
    }

    private record ConcurrencyStats(long elapsedMillis, int maxConcurrent) {}

    private ConcurrencyStats runConcurrentPaymentsWithProbe(String mode, int requestCount) throws Exception {
        AtomicInteger active = new AtomicInteger(0);
        AtomicInteger maxConcurrent = new AtomicInteger(0);
        PaymentService service = new PaymentService(mode) {
            @Override
            protected void simulatePaymentCall() {
                int current = active.incrementAndGet();
                maxConcurrent.accumulateAndGet(current, Math::max);
                try {
                    super.simulatePaymentCall();
                } finally {
                    active.decrementAndGet();
                }
            }
        };
        long elapsedMillis = runConcurrentPayments(service, mode, requestCount);
        assertThat(active).hasValue(0);
        return new ConcurrencyStats(elapsedMillis, maxConcurrent.get());
    }

    private long runConcurrentPayments(PaymentService service, String mode, int requestCount) throws Exception {
        CountDownLatch ready = new CountDownLatch(requestCount);
        CountDownLatch start = new CountDownLatch(1);
        try (var executor = Executors.newFixedThreadPool(requestCount)) {
            List<? extends java.util.concurrent.Future<String>> futures = java.util.stream.IntStream.range(0, requestCount)
                    .mapToObj(index -> executor.submit(() -> {
                        ready.countDown();
                        assertThat(start.await(5, TimeUnit.SECONDS)).isTrue();
                        return service.processPayment(mode + "-" + index);
                    }))
                    .toList();

            assertThat(ready.await(5, TimeUnit.SECONDS)).isTrue();
            long startNanos = System.nanoTime();
            start.countDown();
            List<String> responses = futures.stream().map(this::getResult).toList();
            long elapsedMillis = TimeUnit.NANOSECONDS.toMillis(System.nanoTime() - startNanos);

            List<String> expected = java.util.stream.IntStream.range(0, requestCount)
                    .mapToObj(index -> "Payment processed for order: " + mode + "-" + index)
                    .toList();
            assertThat(responses).containsExactlyInAnyOrderElementsOf(expected);
            return elapsedMillis;
        }
    }

    private String getResult(java.util.concurrent.Future<String> result) {
        try {
            return result.get(10, TimeUnit.SECONDS);
        } catch (Exception exception) {
            throw new AssertionError("Concurrent payment task failed", exception);
        }
    }
}
