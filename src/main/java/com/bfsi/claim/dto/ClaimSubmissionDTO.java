package com.bfsi.claim.dto;

import jakarta.validation.constraints.*;
import lombok.Data;

import java.math.BigDecimal;
import java.time.LocalDate;
import java.util.List;

@Data
public class ClaimSubmissionDTO {

    @NotBlank(message = "Claim ID is required")
    private String claimId;

    @NotBlank(message = "Customer name is required")
    private String customerName;

    @NotBlank(message = "Policy number is required")
    private String policyNumber;

    @NotBlank(message = "Claim type is required")
    private String claimType;

    @NotNull(message = "Claim amount is required")
    @DecimalMin(value = "1.0", message = "Claim amount must be greater than 0")
    private BigDecimal claimAmount;

    @NotNull(message = "Incident date is required")
    @PastOrPresent(message = "Incident date cannot be in the future")
    private LocalDate incidentDate;

    @NotBlank(message = "Description is required")
    @Size(min = 20, message = "Description must be at least 20 characters")
    private String description;

    private List<String> documentsUploaded;
}
