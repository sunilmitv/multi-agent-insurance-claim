package com.bfsi.claim.workflow;

import com.bfsi.claim.agent.*;
import com.bfsi.claim.model.ClaimRequest;
import com.bfsi.claim.repository.ClaimRepository;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Service
public class ClaimWorkflowOrchestrator {

    private final ClaimValidationAgent validationAgent;
    private final PolicyVerificationAgent policyAgent;
    private final DocumentVerificationAgent documentAgent;
    private final FraudDetectionAgent fraudAgent;
    private final RiskAssessmentAgent riskAgent;
    private final RecommendationAgent recommendationAgent;
    private final ClaimRepository claimRepository;

    public ClaimWorkflowOrchestrator(
            ClaimValidationAgent validationAgent,
            PolicyVerificationAgent policyAgent,
            DocumentVerificationAgent documentAgent,
            FraudDetectionAgent fraudAgent,
            RiskAssessmentAgent riskAgent,
            RecommendationAgent recommendationAgent,
            ClaimRepository claimRepository) {
        this.validationAgent = validationAgent;
        this.policyAgent = policyAgent;
        this.documentAgent = documentAgent;
        this.fraudAgent = fraudAgent;
        this.riskAgent = riskAgent;
        this.recommendationAgent = recommendationAgent;
        this.claimRepository = claimRepository;
    }

    @Transactional
    public ClaimRequest process(ClaimRequest claim) {

        // Node 1: Claim Validation
        claim = validationAgent.validate(claim);

        // Conditional Edge: If validation fails, skip to recommendation (REJECTED path)
        if ("FAIL".equals(claim.getValidationStatus())) {
            claim = recommendationAgent.recommend(claim);
            return claimRepository.save(claim);
        }

        // Node 2: Policy Verification
        claim = policyAgent.verify(claim);

        // Conditional Edge: If policy not eligible, skip to recommendation (REJECTED path)
        if (claim.getPolicyEligible() != null && !claim.getPolicyEligible()) {
            claim = recommendationAgent.recommend(claim);
            return claimRepository.save(claim);
        }

        // Node 3: Document Verification
        claim = documentAgent.verify(claim);

        // Node 4: Fraud Detection
        claim = fraudAgent.detect(claim);

        // Node 5: Risk Assessment
        claim = riskAgent.assess(claim);

        // Node 6: Recommendation (with conditional routing)
        claim = recommendationAgent.recommend(claim);

        // Save and return - Human Review will be triggered via separate API if MANUAL_REVIEW
        return claimRepository.save(claim);
    }
}
