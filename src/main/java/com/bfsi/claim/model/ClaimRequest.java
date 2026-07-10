package com.bfsi.claim.model;

import jakarta.persistence.*;
import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Data;
import lombok.NoArgsConstructor;

import java.math.BigDecimal;
import java.time.LocalDate;
import java.time.LocalDateTime;
import java.util.List;

@Entity
@Table(name = "claim_requests")
@Data
@Builder
@NoArgsConstructor
@AllArgsConstructor
public class ClaimRequest {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(unique = true, nullable = false)
    private String claimId;

    private String customerName;
    private String policyNumber;
    private String claimType;
    private BigDecimal claimAmount;
    private LocalDate incidentDate;

    @Column(length = 2000)
    private String description;

    @ElementCollection
    @CollectionTable(name = "claim_documents", joinColumns = @JoinColumn(name = "claim_id"))
    @Column(name = "document_name")
    private List<String> documentsUploaded;

    private String validationStatus;

    @Column(length = 1000)
    private String validationReason;

    private String policyStatus;
    private BigDecimal coverageAmount;
    private Boolean policyEligible;

    @Column(length = 1000)
    private String coverageReason;

    @ElementCollection
    @CollectionTable(name = "missing_documents", joinColumns = @JoinColumn(name = "claim_id"))
    @Column(name = "document_name")
    private List<String> missingDocuments;

    private String documentStatus;

    private Integer fraudScore;

    @ElementCollection
    @CollectionTable(name = "fraud_indicators", joinColumns = @JoinColumn(name = "claim_id"))
    @Column(name = "indicator")
    private List<String> fraudIndicators;

    private Integer riskScore;
    private String riskLevel;

    private String recommendation;

    @Column(length = 2000)
    private String recommendationReason;

    private String reviewerDecision;

    @Column(length = 2000)
    private String reviewerComments;

    private String finalDecision;

    @Column(length = 5000)
    private String auditLog;

    private String graphPath;

    private LocalDateTime createdAt;
    private LocalDateTime updatedAt;

    @PrePersist
    protected void onCreate() {
        createdAt = LocalDateTime.now();
        updatedAt = LocalDateTime.now();
    }

    @PreUpdate
    protected void onUpdate() {
        updatedAt = LocalDateTime.now();
    }
}
