package com.bfsi.claim.agent;

import com.bfsi.claim.model.ClaimRequest;
import org.springframework.stereotype.Component;

import java.math.BigDecimal;
import java.time.LocalDate;
import java.util.ArrayList;
import java.util.List;

@Component
public class ClaimValidationAgent {

    private static final BigDecimal MAX_CLAIM_AMOUNT = new BigDecimal("10000000");
    private static final List<String> VALID_CLAIM_TYPES = List.of(
            "HEALTH", "MOTOR", "PROPERTY", "LIFE", "TRAVEL", "ACCIDENT"
    );

    public ClaimRequest validate(ClaimRequest claim) {
        List<String> reasons = new ArrayList<>();

        if (claim.getClaimId() == null || claim.getClaimId().isBlank()) {
            reasons.add("Missing claim ID");
        }
        if (claim.getCustomerName() == null || claim.getCustomerName().isBlank()) {
            reasons.add("Missing customer name");
        }
        if (claim.getPolicyNumber() == null || claim.getPolicyNumber().isBlank()) {
            reasons.add("Missing policy number");
        }
        if (claim.getClaimType() == null || !VALID_CLAIM_TYPES.contains(claim.getClaimType().toUpperCase())) {
            reasons.add("Invalid or missing claim type. Must be one of: " + VALID_CLAIM_TYPES);
        }
        if (claim.getClaimAmount() == null || claim.getClaimAmount().compareTo(BigDecimal.ZERO) <= 0) {
            reasons.add("Claim amount must be greater than 0");
        }
        if (claim.getClaimAmount() != null && claim.getClaimAmount().compareTo(MAX_CLAIM_AMOUNT) > 0) {
            reasons.add("Claim amount exceeds maximum allowed limit of " + MAX_CLAIM_AMOUNT);
        }
        if (claim.getIncidentDate() == null) {
            reasons.add("Missing incident date");
        }
        if (claim.getIncidentDate() != null && claim.getIncidentDate().isAfter(LocalDate.now())) {
            reasons.add("Incident date cannot be in the future");
        }
        if (claim.getIncidentDate() != null && claim.getIncidentDate().isBefore(LocalDate.now().minusYears(1))) {
            reasons.add("Incident date is older than 1 year - claim may be time-barred");
        }
        if (claim.getDescription() == null || claim.getDescription().trim().length() < 20) {
            reasons.add("Incident description is too short (minimum 20 characters)");
        }

        if (reasons.isEmpty()) {
            claim.setValidationStatus("PASS");
            claim.setValidationReason("All mandatory fields are valid. Claim type, amount, and incident date are within acceptable parameters.");
        } else {
            claim.setValidationStatus("FAIL");
            claim.setValidationReason("Validation failed: " + String.join("; ", reasons));
        }

        appendAuditLog(claim, "CLAIM_VALIDATION", claim.getValidationStatus(), claim.getValidationReason());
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
