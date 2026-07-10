package com.bfsi.claim.service;

import com.bfsi.claim.agent.HumanReviewAgent;
import com.bfsi.claim.dto.ClaimStateDTO;
import com.bfsi.claim.dto.ClaimSubmissionDTO;
import com.bfsi.claim.dto.ReviewDecisionDTO;
import com.bfsi.claim.model.ClaimRequest;
import com.bfsi.claim.repository.ClaimRepository;
import com.bfsi.claim.workflow.ClaimWorkflowOrchestrator;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.List;
import java.util.stream.Collectors;

@Service
public class ClaimService {

    private final ClaimRepository claimRepository;
    private final ClaimWorkflowOrchestrator orchestrator;
    private final HumanReviewAgent humanReviewAgent;

    public ClaimService(ClaimRepository claimRepository,
                        ClaimWorkflowOrchestrator orchestrator,
                        HumanReviewAgent humanReviewAgent) {
        this.claimRepository = claimRepository;
        this.orchestrator = orchestrator;
        this.humanReviewAgent = humanReviewAgent;
    }

    @Transactional
    public ClaimStateDTO submitClaim(ClaimSubmissionDTO dto) {
        if (claimRepository.existsByClaimId(dto.getClaimId())) {
            throw new IllegalArgumentException("Claim ID " + dto.getClaimId() + " already exists.");
        }

        ClaimRequest claim = new ClaimRequest();
        claim.setClaimId(dto.getClaimId());
        claim.setCustomerName(dto.getCustomerName());
        claim.setPolicyNumber(dto.getPolicyNumber());
        claim.setClaimType(dto.getClaimType() != null ? dto.getClaimType().toUpperCase() : null);
        claim.setClaimAmount(dto.getClaimAmount());
        claim.setIncidentDate(dto.getIncidentDate());
        claim.setDescription(dto.getDescription());
        claim.setDocumentsUploaded(dto.getDocumentsUploaded());

        ClaimRequest processed = orchestrator.process(claim);
        return toDTO(processed);
    }

    @Transactional
    public ClaimStateDTO submitReviewDecision(ReviewDecisionDTO dto) {
        ClaimRequest claim = claimRepository.findByClaimId(dto.getClaimId())
                .orElseThrow(() -> new IllegalArgumentException("Claim not found: " + dto.getClaimId()));

        if (!"PENDING_REVIEW".equals(claim.getFinalDecision()) &&
                !"PENDING_DOCUMENTS".equals(claim.getFinalDecision())) {
            throw new IllegalStateException("Claim " + dto.getClaimId() +
                    " is not pending review. Current status: " + claim.getFinalDecision());
        }

        ClaimRequest updated = humanReviewAgent.applyReview(claim, dto.getDecision(), dto.getComments());
        return toDTO(claimRepository.save(updated));
    }

    public ClaimStateDTO getClaimById(String claimId) {
        return claimRepository.findByClaimId(claimId)
                .map(this::toDTO)
                .orElseThrow(() -> new IllegalArgumentException("Claim not found: " + claimId));
    }

    public List<ClaimStateDTO> getAllClaims() {
        return claimRepository.findAllByOrderByCreatedAtDesc()
                .stream().map(this::toDTO).collect(Collectors.toList());
    }

    public List<ClaimStateDTO> getManualReviewQueue() {
        return claimRepository.findByFinalDecision("PENDING_REVIEW")
                .stream().map(this::toDTO).collect(Collectors.toList());
    }

    public List<ClaimStateDTO> getClaimsByDecision(String decision) {
        return claimRepository.findByFinalDecisionOrderByCreatedAtDesc(decision)
                .stream().map(this::toDTO).collect(Collectors.toList());
    }

    private ClaimStateDTO toDTO(ClaimRequest claim) {
        ClaimStateDTO dto = new ClaimStateDTO();
        dto.setId(claim.getId());
        dto.setClaimId(claim.getClaimId());
        dto.setCustomerName(claim.getCustomerName());
        dto.setPolicyNumber(claim.getPolicyNumber());
        dto.setClaimType(claim.getClaimType());
        dto.setClaimAmount(claim.getClaimAmount());
        dto.setIncidentDate(claim.getIncidentDate());
        dto.setDescription(claim.getDescription());
        dto.setDocumentsUploaded(claim.getDocumentsUploaded());
        dto.setMissingDocuments(claim.getMissingDocuments());
        dto.setValidationStatus(claim.getValidationStatus());
        dto.setValidationReason(claim.getValidationReason());
        dto.setPolicyStatus(claim.getPolicyStatus());
        dto.setCoverageAmount(claim.getCoverageAmount());
        dto.setPolicyEligible(claim.getPolicyEligible());
        dto.setCoverageReason(claim.getCoverageReason());
        dto.setDocumentStatus(claim.getDocumentStatus());
        dto.setFraudScore(claim.getFraudScore());
        dto.setFraudIndicators(claim.getFraudIndicators());
        dto.setRiskScore(claim.getRiskScore());
        dto.setRiskLevel(claim.getRiskLevel());
        dto.setRecommendation(claim.getRecommendation());
        dto.setRecommendationReason(claim.getRecommendationReason());
        dto.setReviewerDecision(claim.getReviewerDecision());
        dto.setReviewerComments(claim.getReviewerComments());
        dto.setFinalDecision(claim.getFinalDecision());
        dto.setAuditLog(claim.getAuditLog());
        dto.setGraphPath(claim.getGraphPath());
        dto.setCreatedAt(claim.getCreatedAt());
        dto.setUpdatedAt(claim.getUpdatedAt());
        return dto;
    }
}
