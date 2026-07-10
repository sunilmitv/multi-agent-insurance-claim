package com.bfsi.claim.agent;

import com.bfsi.claim.model.ClaimRequest;
import org.springframework.stereotype.Component;

import java.util.ArrayList;
import java.util.List;

@Component
public class RecommendationAgent {

    public ClaimRequest recommend(ClaimRequest claim) {
        String recommendation;
        List<String> reasons = new ArrayList<>();

        if ("FAIL".equals(claim.getValidationStatus())) {
            recommendation = "REJECTED";
            reasons.add("Claim validation failed: " + claim.getValidationReason());
        } else if (claim.getPolicyEligible() != null && !claim.getPolicyEligible()) {
            recommendation = "REJECTED";
            reasons.add("Policy not eligible: " + claim.getCoverageReason());
        } else if (claim.getFraudScore() != null && claim.getFraudScore() > 60) {
            recommendation = "MANUAL_REVIEW";
            reasons.add("High fraud score (" + claim.getFraudScore() + "/100) detected. Requires investigation.");
            if (claim.getFraudIndicators() != null && !claim.getFraudIndicators().isEmpty()) {
                reasons.add("Fraud indicators: " + String.join("; ", claim.getFraudIndicators()));
            }
        } else if (claim.getMissingDocuments() != null && !claim.getMissingDocuments().isEmpty()) {
            recommendation = "MANUAL_REVIEW";
            reasons.add("Missing required documents: " + String.join(", ", claim.getMissingDocuments()));
            reasons.add("Officer may request additional documentation.");
        } else if (claim.getRiskScore() != null && claim.getRiskScore() < 40) {
            recommendation = "APPROVED";
            reasons.add("Low risk score (" + claim.getRiskScore() + "/100). All checks passed.");
            reasons.add("Policy eligible, documents complete, fraud score within acceptable range.");
        } else if (claim.getRiskScore() != null && claim.getRiskScore() <= 70) {
            recommendation = "MANUAL_REVIEW";
            reasons.add("Borderline risk score (" + claim.getRiskScore() + "/100). Human assessment required.");
        } else {
            recommendation = "MANUAL_REVIEW";
            reasons.add("High risk score (" + (claim.getRiskScore() != null ? claim.getRiskScore() : "N/A") + "/100). Requires officer validation.");
        }

        claim.setRecommendation(recommendation);
        claim.setRecommendationReason(String.join(" | ", reasons));

        if (!"MANUAL_REVIEW".equals(recommendation)) {
            claim.setFinalDecision(recommendation);
            appendAuditLog(claim, "RECOMMENDATION", recommendation, claim.getRecommendationReason());
            appendAuditLog(claim, "FINAL_DECISION", recommendation, "Auto-decided based on agent analysis.");
        } else {
            appendAuditLog(claim, "RECOMMENDATION", recommendation, claim.getRecommendationReason());
            claim.setFinalDecision("PENDING_REVIEW");
        }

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
}
