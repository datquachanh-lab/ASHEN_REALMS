package com.ashenrealms.r5harness.test;

import org.junit.jupiter.api.Test;

import java.io.FileWriter;
import java.io.PrintWriter;
import java.lang.reflect.Method;
import java.util.*;

/**
 * Lightweight Standalone Test Runner for R5.4.3 Test Suite.
 * Executes all @Test methods via reflection, formats evidence, and writes R5_4_3_AUTOMATED_TEST_RESULTS.json.
 */
public final class R543TestRunner {

    public static void main(String[] args) {
        String reportPath = args.length > 0 ? args[0] : "R5_4_3_AUTOMATED_TEST_RESULTS.json";
        Class<?> testClass = R543TestSuite.class;

        List<Map<String, Object>> testResults = new ArrayList<>();
        int passed = 0;
        int failed = 0;
        long overallStartNano = System.nanoTime();

        System.out.println("==================================================");
        System.out.println("Running R5.4.3 Automated Java 21 Test Suite (9 Categories)");
        System.out.println("Target: " + testClass.getName());
        System.out.println("==================================================");

        for (Method m : testClass.getDeclaredMethods()) {
            if (m.isAnnotationPresent(Test.class)) {
                String testName = m.getName();
                long startNano = System.nanoTime();
                boolean ok = false;
                String error = null;

                try {
                    Object instance = testClass.getDeclaredConstructor().newInstance();
                    m.invoke(instance);
                    ok = true;
                    passed++;
                    System.out.printf("[PASS] %s (%.2f ms)%n", testName, (System.nanoTime() - startNano) / 1_000_000.0);
                } catch (Throwable t) {
                    failed++;
                    Throwable cause = t.getCause() != null ? t.getCause() : t;
                    error = cause.getClass().getSimpleName() + ": " + cause.getMessage();
                    System.err.printf("[FAIL] %s: %s%n", testName, error);
                    cause.printStackTrace();
                }

                long durationMs = (System.nanoTime() - startNano) / 1_000_000L;
                Map<String, Object> record = new LinkedHashMap<>();
                record.put("test_name", testName);
                record.put("status", ok ? "PASS" : "FAIL");
                record.put("duration_ms", durationMs);
                if (error != null) record.put("error", error);
                testResults.add(record);
            }
        }

        long totalDurMs = (System.nanoTime() - overallStartNano) / 1_000_000L;
        System.out.println("==================================================");
        System.out.printf("Results: %d total, %d passed, %d failed in %d ms%n", (passed + failed), passed, failed, totalDurMs);
        System.out.println("==================================================");

        Map<String, Object> root = new LinkedHashMap<>();
        root.put("revision", "R5.4.3");
        root.put("suite", "R543TestSuite");
        root.put("total_tests", passed + failed);
        root.put("passed", passed);
        root.put("failed", failed);
        root.put("all_passed", failed == 0);
        root.put("total_duration_ms", totalDurMs);
        root.put("tests", testResults);

        try (PrintWriter pw = new PrintWriter(new FileWriter(reportPath))) {
            pw.println(toJson(root, 0));
            System.out.println("Test report written to: " + reportPath);
        } catch (Exception e) {
            e.printStackTrace();
        }

        if (failed > 0) {
            System.exit(1);
        }
    }

    @SuppressWarnings("unchecked")
    private static String toJson(Object obj, int indent) {
        String ind = "  ".repeat(indent);
        String nextInd = "  ".repeat(indent + 1);
        if (obj == null) return "null";
        if (obj instanceof String s) return "\"" + s.replace("\"", "\\\"").replace("\n", "\\n") + "\"";
        if (obj instanceof Number || obj instanceof Boolean) return String.valueOf(obj);
        if (obj instanceof Map<?, ?> map) {
            StringBuilder sb = new StringBuilder("{\n");
            int i = 0;
            for (Map.Entry<?, ?> e : map.entrySet()) {
                if (i++ > 0) sb.append(",\n");
                sb.append(nextInd).append("\"").append(e.getKey()).append("\": ").append(toJson(e.getValue(), indent + 1));
            }
            sb.append("\n").append(ind).append("}");
            return sb.toString();
        }
        if (obj instanceof List<?> list) {
            StringBuilder sb = new StringBuilder("[\n");
            int i = 0;
            for (Object item : list) {
                if (i++ > 0) sb.append(",\n");
                sb.append(nextInd).append(toJson(item, indent + 1));
            }
            sb.append("\n").append(ind).append("]");
            return sb.toString();
        }
        return "\"" + obj + "\"";
    }
}
