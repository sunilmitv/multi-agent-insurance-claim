package com.bfsi.claim.agent;

import com.bfsi.claim.model.ClaimRequest;
import org.springframework.stereotype.Component;

import java.util.Set;

@Component
public class HumanReviewAgent {

    private static final Set<String> VALID_DECISIONS = Set.of("APPROVED", "REJECTED", "REQUEST_DOCUMENTS");

    public ClaimRequest applyReview(ClaimRequest claim, String decision, String comments) {
        String normalizedDecision = decision.toUpperCase().trim();

        if (!VALID_DECISIONS.contains(normalizedDecision)) {
            throw new IllegalArgumentException("Invalid review decision: " + decision +
                    ". Must be APPROVED, REJECTED, or REQUEST_DOCUMENTS.");
        }

        claim.setReviewerDecision(normalizedDecision);
        claim.setReviewerComments(comments);

        if ("REQUEST_DOCUMENTS".equals(normalizedDecision)) {
            claim.setFinalDecision("PENDING_DOCUMENTS");
        } else {
            claim.setFinalDecision(normalizedDecision);
        }

        appendAuditLog(claim, "HUMAN_REVIEW", normalizedDecision,
                "Reviewer decision: " + normalizedDecision +
                        (comments != null && !comments.isBlank() ? " | Comments: " + comments : ""));
        appendAuditLog(claim, "FINAL_DECISION", claim.getFinalDecision(),
                "Final decision recorded after human review.");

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
