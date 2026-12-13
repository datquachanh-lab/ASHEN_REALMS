package com.ashenrealms.r5harness.test;

import com.google.gson.GsonBuilder;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.*;
import org.junit.platform.engine.discovery.DiscoverySelectors;
import org.junit.platform.launcher.*;
import org.junit.platform.launcher.core.*;
import org.junit.platform.launcher.listeners.*;

public final class R543TestRunner {
    public static void main(String[] args) throws Exception {
        var request = LauncherDiscoveryRequestBuilder.request()
            .selectors(DiscoverySelectors.selectPackage("com.ashenrealms.r5harness")).build();
        var summary = new SummaryGeneratingListener();
        List<Map<String,String>> cases = new ArrayList<>();
        var detail = new TestExecutionListener() {
            public void executionFinished(TestIdentifier id, org.junit.platform.engine.TestExecutionResult result) {
                if (!id.isTest()) return;
                var row = new LinkedHashMap<String,String>();
                row.put("id", id.getUniqueId());
                row.put("name", id.getDisplayName());
                row.put("status", result.getStatus().name());
                result.getThrowable().ifPresent(t -> row.put("failure", t.toString()));
                cases.add(row);
                System.out.println(row);
            }
        };
        var launcher = LauncherFactory.create();
        launcher.registerTestExecutionListeners(summary, detail);
        launcher.execute(request);
        var s = summary.getSummary();
        var out = new java.io.PrintWriter(System.out,true);
        s.printFailuresTo(out);
        s.printTo(out);
        var report = new LinkedHashMap<String,Object>();
        report.put("revision","R5.4.3.1");
        report.put("found",s.getTestsFoundCount());
        report.put("passed",s.getTestsSucceededCount());
        report.put("failed",s.getTestsFailedCount());
        report.put("skipped",s.getTestsSkippedCount());
        report.put("aborted",s.getTestsAbortedCount());
        report.put("executions",cases);
        Files.writeString(Path.of(args[0]),new GsonBuilder().setPrettyPrinting().create().toJson(report));
        if (s.getTotalFailureCount() > 0 || s.getTestsSucceededCount() == 0) System.exit(1);
    }
}
