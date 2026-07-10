package com.bfsi.claim.dto;

import lombok.Data;

import java.math.BigDecimal;
import java.time.LocalDate;
import java.time.LocalDateTime;
import java.util.List;

@Data
public class ClaimStateDTO {
    private Long id;
    private String claimId;
    private String customerName;
    private String policyNumber;
    private String claimType;
    private BigDecimal claimAmount;
    private LocalDate incidentDate;
    private String description;
    private List<String> documentsUploaded;
    private List<String> missingDocuments;

    private String validationStatus;
    private String validationReason;

    private String policyStatus;
    private BigDecimal coverageAmount;
    private Boolean policyEligible;
    private String coverageReason;

    private String documentStatus;

    private Integer fraudScore;
    private List<String> fraudIndicators;

    private Integer riskScore;
    private String riskLevel;

    private String recommendation;
    private String recommendationReason;

    private String reviewerDecision;
    private String reviewerComments;

    private String finalDecision;
    private String auditLog;
    private String graphPath;

    private LocalDateTime createdAt;
    private LocalDateTime updatedAt;
}
