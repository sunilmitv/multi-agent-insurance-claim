package com.bfsi.claim.dto;

import jakarta.validation.constraints.NotBlank;
import lombok.Data;

@Data
public class ReviewDecisionDTO {

    @NotBlank(message = "Claim ID is required")
    private String claimId;

    @NotBlank(message = "Decision is required")
    private String decision;

    private String comments;
}
