package com.bfsi.claim.repository;

import com.bfsi.claim.model.ClaimRequest;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

import java.util.List;
import java.util.Optional;

@Repository
public interface ClaimRepository extends JpaRepository<ClaimRequest, Long> {
    Optional<ClaimRequest> findByClaimId(String claimId);
    List<ClaimRequest> findByFinalDecision(String finalDecision);
    List<ClaimRequest> findByFinalDecisionOrderByCreatedAtDesc(String finalDecision);
    List<ClaimRequest> findAllByOrderByCreatedAtDesc();
    boolean existsByClaimId(String claimId);
}
