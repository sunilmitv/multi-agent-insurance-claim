package com.bfsi.claim.agent;

import com.bfsi.claim.model.ClaimRequest;
import org.springframework.stereotype.Component;

import java.math.BigDecimal;
import java.util.HashMap;
import java.util.Map;

@Component
public class PolicyVerificationAgent {

    private static final Map<String, PolicyInfo> POLICY_DB = new HashMap<>();

    static {
        POLICY_DB.put("POL-001", new PolicyInfo("ACTIVE", new BigDecimal("500000"), true, "HEALTH"));
        POLICY_DB.put("POL-002", new PolicyInfo("ACTIVE", new BigDecimal("200000"), true, "MOTOR"));
        POLICY_DB.put("POL-003", new PolicyInfo("EXPIRED", new BigDecimal("300000"), false, "PROPERTY"));
        POLICY_DB.put("POL-004", new PolicyInfo("ACTIVE", new BigDecimal("1000000"), true, "LIFE"));
        POLICY_DB.put("POL-005", new PolicyInfo("ACTIVE", new BigDecimal("150000"), true, "TRAVEL"));
        POLICY_DB.put("POL-006", new PolicyInfo("LAPSED", new BigDecimal("400000"), false, "HEALTH"));
        POLICY_DB.put("POL-007", new PolicyInfo("ACTIVE", new BigDecimal("750000"), true, "ACCIDENT"));
        POLICY_DB.put("POL-008", new PolicyInfo("ACTIVE", new BigDecimal("250000"), true, "MOTOR"));
        POLICY_DB.put("POL-FRAUD-01", new PolicyInfo("ACTIVE", new BigDecimal("100000"), true, "HEALTH"));
    }

    public ClaimRequest verify(ClaimRequest claim) {
        String policyNumber = claim.getPolicyNumber();
        PolicyInfo policy = POLICY_DB.get(policyNumber);

        if (policy == null) {
            claim.setPolicyStatus("NOT_FOUND");
            claim.setPolicyEligible(false);
            claim.setCoverageAmount(BigDecimal.ZERO);
            claim.setCoverageReason("Policy number " + policyNumber + " does not exist in our records.");
        } else {
            claim.setPolicyStatus(policy.status);
            claim.setCoverageAmount(policy.coverageAmount);

            if (!policy.active) {
                claim.setPolicyEligible(false);
                claim.setCoverageReason("Policy is " + policy.status + ". Premium payments may be overdue.");
            } else if (claim.getClaimAmount().compareTo(policy.coverageAmount) > 0) {
                claim.setPolicyEligible(false);
                claim.setCoverageReason("Claim amount (" + claim.getClaimAmount() +
                        ") exceeds coverage limit (" + policy.coverageAmount + ").");
            } else if (!policy.claimType.equalsIgnoreCase(claim.getClaimType())) {
                claim.setPolicyEligible(false);
                claim.setCoverageReason("Policy covers " + policy.claimType +
                        " claims only. Submitted claim type is " + claim.getClaimType() + ".");
            } else {
                claim.setPolicyEligible(true);
                claim.setCoverageReason("Policy is active. Coverage amount: " + policy.coverageAmount +
                        ". Claim amount is within limits. Claim type matches policy.");
            }
        }

        appendAuditLog(claim, "POLICY_VERIFICATION",
                claim.getPolicyEligible() != null && claim.getPolicyEligible() ? "PASS" : "FAIL",
                claim.getCoverageReason());
        return claim;
    }

    private void appendAuditLog(ClaimRequest claim, String node, String status, String reason) {
        String entry = String.format("[%s] Node: %s | Status: %s | %s\n",
                java.time.LocalDateTime.now(), node, status, reason);
        String existing = claim.getAuditLog() != null ? claim.getAuditLog() : "";
        claim.setAuditLog(existing + entry);
        String path = claim.getGraphPath() != null ? claim.getGraphPath() : "";
        claim.setGraphPath(path.isEmpty() ? node : path + " -> " + node);
    }

    private record PolicyInfo(String status, BigDecimal coverageAmount, boolean active, String claimType) {}
}
