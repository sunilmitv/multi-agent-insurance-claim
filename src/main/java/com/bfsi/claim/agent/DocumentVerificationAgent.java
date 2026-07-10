package com.bfsi.claim.agent;

import com.bfsi.claim.model.ClaimRequest;
import org.springframework.stereotype.Component;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;

@Component
public class DocumentVerificationAgent {

    private static final Map<String, List<String>> REQUIRED_DOCS = Map.of(
            "HEALTH", List.of("Hospital Report", "Medical Bills", "Discharge Summary", "Doctor Prescription"),
            "MOTOR", List.of("Police FIR", "Repair Estimate", "RC Book", "Driving License"),
            "PROPERTY", List.of("Police FIR", "Property Damage Photos", "Repair Estimate", "Ownership Proof"),
            "LIFE", List.of("Death Certificate", "Post Mortem Report", "Nominee ID Proof", "Original Policy Document"),
            "TRAVEL", List.of("Travel Itinerary", "Cancellation Proof", "Medical Report", "Travel Insurance Card"),
            "ACCIDENT", List.of("Police FIR", "Hospital Report", "Accident Photos", "Witness Statement")
    );

    public ClaimRequest verify(ClaimRequest claim) {
        List<String> required = REQUIRED_DOCS.getOrDefault(
                claim.getClaimType() != null ? claim.getClaimType().toUpperCase() : "",
                List.of("Policy Document", "Incident Report")
        );

        List<String> uploaded = claim.getDocumentsUploaded() != null ? claim.getDocumentsUploaded() : new ArrayList<>();
        List<String> missing = new ArrayList<>();

        for (String doc : required) {
            boolean found = uploaded.stream()
                    .anyMatch(u -> u.toLowerCase().contains(doc.toLowerCase().split(" ")[0].toLowerCase()));
            if (!found) {
                missing.add(doc);
            }
        }

        claim.setMissingDocuments(missing);

        if (missing.isEmpty()) {
            claim.setDocumentStatus("COMPLETE");
        } else if (missing.size() <= 1) {
            claim.setDocumentStatus("PARTIAL");
        } else {
            claim.setDocumentStatus("INCOMPLETE");
        }

        String reason = missing.isEmpty()
                ? "All required documents verified: " + String.join(", ", required)
                : "Missing documents: " + String.join(", ", missing) + ". Uploaded: " + String.join(", ", uploaded);

        appendAuditLog(claim, "DOCUMENT_VERIFICATION", claim.getDocumentStatus(), reason);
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
