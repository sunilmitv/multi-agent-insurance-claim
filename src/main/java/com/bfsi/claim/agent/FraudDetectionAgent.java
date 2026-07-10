package com.bfsi.claim.agent;

import com.bfsi.claim.model.ClaimRequest;
import com.bfsi.claim.repository.ClaimRepository;
import org.springframework.stereotype.Component;

import java.math.BigDecimal;
import java.time.LocalDate;
import java.util.ArrayList;
import java.util.List;

@Component
public class FraudDetectionAgent {

    private final ClaimRepository claimRepository;

    private static final List<String> SUSPICIOUS_KEYWORDS = List.of(
            "fire", "theft", "stolen", "total loss", "complete damage", "emergency",
            "urgent", "immediately", "cash only", "no receipt"
    );

    private static final BigDecimal HIGH_VALUE_THRESHOLD = new BigDecimal("300000");

    public FraudDetectionAgent(ClaimRepository claimRepository) {
        this.claimRepository = claimRepository;
    }

    public ClaimRequest detect(ClaimRequest claim) {
        List<String> indicators = new ArrayList<>();
        int score = 0;

        long existingClaims = claimRepository.findAll().stream()
                .filter(c -> c.getPolicyNumber() != null &&
                        c.getPolicyNumber().equals(claim.getPolicyNumber()) &&
                        !c.getClaimId().equals(claim.getClaimId()))
                .count();
        if (existingClaims >= 2) {
            indicators.add("Multiple claims (" + existingClaims + ") found for this policy number");
            score += 30;
        } else if (existingClaims == 1) {
            indicators.add("Previous claim exists for this policy number");
            score += 15;
        }

        if (claim.getClaimAmount() != null && claim.getClaimAmount().compareTo(HIGH_VALUE_THRESHOLD) > 0) {
            indicators.add("High claim amount: " + claim.getClaimAmount());
            score += 20;
        }

        if (claim.getIncidentDate() != null) {
            LocalDate today = LocalDate.now();
            long daysOld = java.time.temporal.ChronoUnit.DAYS.between(claim.getIncidentDate(), today);
            if (daysOld > 180) {
                indicators.add("Claim filed " + daysOld + " days after incident");
                score += 20;
            } else if (daysOld > 30) {
                indicators.add("Claim filed " + daysOld + " days after incident (delayed filing)");
                score += 10;
            }
        }

        if (claim.getDescription() != null) {
            String descLower = claim.getDescription().toLowerCase();
            List<String> found = SUSPICIOUS_KEYWORDS.stream()
                    .filter(descLower::contains).toList();
            if (!found.isEmpty()) {
                indicators.add("Suspicious keywords in description: " + String.join(", ", found));
                score += Math.min(found.size() * 10, 25);
            }
        }

        boolean duplicateExists = claimRepository.findAll().stream()
                .anyMatch(c -> c.getPolicyNumber() != null &&
                        c.getPolicyNumber().equals(claim.getPolicyNumber()) &&
                        c.getClaimType() != null &&
                        c.getClaimType().equals(claim.getClaimType()) &&
                        c.getIncidentDate() != null &&
                        c.getIncidentDate().equals(claim.getIncidentDate()) &&
                        !c.getClaimId().equals(claim.getClaimId()));
        if (duplicateExists) {
            indicators.add("Potential duplicate: same policy, claim type, and incident date exists");
            score += 40;
        }

        if (claim.getDocumentsUploaded() == null || claim.getDocumentsUploaded().isEmpty()) {
            indicators.add("No documents uploaded - high fraud risk");
            score += 15;
        }

        score = Math.min(score, 100);

        claim.setFraudScore(score);
        claim.setFraudIndicators(indicators);

        String status = score > 60 ? "HIGH_RISK" : score > 30 ? "MEDIUM_RISK" : "LOW_RISK";
        String reason = indicators.isEmpty()
                ? "No fraud indicators detected. Fraud score: " + score
                : "Fraud indicators: " + String.join("; ", indicators) + ". Fraud score: " + score;

        appendAuditLog(claim, "FRAUD_DETECTION", status, reason);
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
