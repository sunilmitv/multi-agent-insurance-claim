package com.bfsi.claim.controller;

import com.bfsi.claim.dto.ClaimStateDTO;
import com.bfsi.claim.dto.ClaimSubmissionDTO;
import com.bfsi.claim.dto.ReviewDecisionDTO;
import com.bfsi.claim.service.ClaimService;
import jakarta.validation.Valid;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.List;
import java.util.Map;

@RestController
@RequestMapping("/api/claims")
@CrossOrigin(origins = "*")
public class ClaimController {

    private final ClaimService claimService;

    public ClaimController(ClaimService claimService) {
        this.claimService = claimService;
    }

    @PostMapping("/submit")
    public ResponseEntity<?> submitClaim(@Valid @RequestBody ClaimSubmissionDTO dto) {
        try {
            ClaimStateDTO result = claimService.submitClaim(dto);
            return ResponseEntity.status(HttpStatus.CREATED).body(result);
        } catch (IllegalArgumentException e) {
            return ResponseEntity.badRequest().body(Map.of("error", e.getMessage()));
        }
    }

    @PostMapping("/review")
    public ResponseEntity<?> submitReview(@Valid @RequestBody ReviewDecisionDTO dto) {
        try {
            ClaimStateDTO result = claimService.submitReviewDecision(dto);
            return ResponseEntity.ok(result);
        } catch (IllegalArgumentException | IllegalStateException e) {
            return ResponseEntity.badRequest().body(Map.of("error", e.getMessage()));
        }
    }

    @GetMapping("/{claimId}")
    public ResponseEntity<?> getClaim(@PathVariable String claimId) {
        try {
            return ResponseEntity.ok(claimService.getClaimById(claimId));
        } catch (IllegalArgumentException e) {
            return ResponseEntity.status(HttpStatus.NOT_FOUND).body(Map.of("error", e.getMessage()));
        }
    }

    @GetMapping
    public ResponseEntity<List<ClaimStateDTO>> getAllClaims() {
        return ResponseEntity.ok(claimService.getAllClaims());
    }

    @GetMapping("/queue/manual-review")
    public ResponseEntity<List<ClaimStateDTO>> getManualReviewQueue() {
        return ResponseEntity.ok(claimService.getManualReviewQueue());
    }

    @GetMapping("/by-decision/{decision}")
    public ResponseEntity<List<ClaimStateDTO>> getByDecision(@PathVariable String decision) {
        return ResponseEntity.ok(claimService.getClaimsByDecision(decision.toUpperCase()));
    }

    @GetMapping("/health")
    public ResponseEntity<Map<String, String>> health() {
        return ResponseEntity.ok(Map.of(
                "status", "UP",
                "service", "Insurance Claim Processing System",
                "version", "1.0.0"
        ));
    }
}
