package com.bfsi.claim.agent;

import com.bfsi.claim.model.ClaimRequest;
import org.springframework.stereotype.Component;

import java.math.BigDecimal;

@Component
public class RiskAssessmentAgent {

    private static final BigDecimal HIGH_AMOUNT_THRESHOLD = new BigDecimal("500000");
    private static final BigDecimal MEDIUM_AMOUNT_THRESHOLD = new BigDecimal("200000");

    public ClaimRequest assess(ClaimRequest claim) {
        int riskScore = 0;

        int fraudScore = claim.getFraudScore() != null ? claim.getFraudScore() : 0;
        riskScore += (int) (fraudScore * 0.40);

        if (claim.getClaimAmount() != null) {
            if (claim.getClaimAmount().compareTo(HIGH_AMOUNT_THRESHOLD) > 0) {
                riskScore += 25;
            } else if (claim.getClaimAmount().compareTo(MEDIUM_AMOUNT_THRESHOLD) > 0) {
                riskScore += 15;
            } else {
                riskScore += 5;
            }
        }

        if (claim.getPolicyEligible() != null && !claim.getPolicyEligible()) {
            riskScore += 20;
        }

        if (claim.getMissingDocuments() != null && !claim.getMissingDocuments().isEmpty()) {
            riskScore += Math.min(claim.getMissingDocuments().size() * 8, 20);
        }

        String claimType = claim.getClaimType() != null ? claim.getClaimType().toUpperCase() : "";
        switch (claimType) {
            case "LIFE" -> riskScore += 15;
            case "PROPERTY" -> riskScore += 10;
            case "MOTOR" -> riskScore += 8;
            case "HEALTH" -> riskScore += 5;
            default -> riskScore += 3;
        }

        riskScore = Math.min(riskScore, 100);

        String riskLevel;
        if (riskScore < 40) {
            riskLevel = "LOW";
        } else if (riskScore <= 70) {
            riskLevel = "MEDIUM";
        } else {
            riskLevel = "HIGH";
        }

        claim.setRiskScore(riskScore);
        claim.setRiskLevel(riskLevel);

        String reason = String.format(
                "Risk Score: %d (%s risk). Fraud contribution: %d pts, Amount contribution: ~%d pts, Document issues: ~%d pts, Claim type: %s",
                riskScore, riskLevel,
                (int)(fraudScore * 0.40),
                claim.getClaimAmount() != null && claim.getClaimAmount().compareTo(HIGH_AMOUNT_THRESHOLD) > 0 ? 25 :
                        claim.getClaimAmount() != null && claim.getClaimAmount().compareTo(MEDIUM_AMOUNT_THRESHOLD) > 0 ? 15 : 5,
                claim.getMissingDocuments() != null ? Math.min(claim.getMissingDocuments().size() * 8, 20) : 0,
                claimType
        );

        appendAuditLog(claim, "RISK_ASSESSMENT", riskLevel + "_RISK", reason);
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
