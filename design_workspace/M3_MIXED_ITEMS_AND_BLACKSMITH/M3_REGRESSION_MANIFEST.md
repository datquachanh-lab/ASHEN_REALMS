# M3_REGRESSION_MANIFEST.md

> **Baseline:** M2.2 + WP-03 Finalized Surefire Reports (`target/surefire-reports/TEST-*.xml`)
> **Total Suites:** 58
> **Total Tests:** 655 (0 errors, 0 failures, 0 skipped)
> **Purpose:** Immutable regression baseline manifest for Milestone 3. Every `(classname, name)` identity below MUST remain passing at M3 completion.

## Suite Summary

| # | Suite (`name`) | Tests | Errors | Failures | Skipped |
|---:|---|---:|---:|---:|---:|
| 1 | `com.ashenrealms.rpg.AshenCommandTest` | 7 | 0 | 0 | 0 |
| 2 | `com.ashenrealms.rpg.AshenRPGTest` | 3 | 0 | 0 | 0 |
| 3 | `com.ashenrealms.rpg.CharacterManagerProgressionTest` | 6 | 0 | 0 | 0 |
| 4 | `com.ashenrealms.rpg.DatabaseAndRepositoryTest` | 5 | 0 | 0 | 0 |
| 5 | `com.ashenrealms.rpg.GuiSecurityTest` | 3 | 0 | 0 | 0 |
| 6 | `com.ashenrealms.rpg.Milestone21IntegrationTest` | 1 | 0 | 0 | 0 |
| 7 | `com.ashenrealms.rpg.RaceAndClassModifierTest` | 3 | 0 | 0 | 0 |
| 8 | `com.ashenrealms.rpg.RaceAndClassTest` | 4 | 0 | 0 | 0 |
| 9 | `com.ashenrealms.rpg.ResourceFoundationTest` | 4 | 0 | 0 | 0 |
| 10 | `com.ashenrealms.rpg.ResourcePersistenceStabilityTest` | 26 | 0 | 0 | 0 |
| 11 | `com.ashenrealms.rpg.ResourcePersistenceTest` | 12 | 0 | 0 | 0 |
| 12 | `com.ashenrealms.rpg.ResourcePostPatchSafetyTest` | 33 | 0 | 0 | 0 |
| 13 | `com.ashenrealms.rpg.StatFoundationTest` | 6 | 0 | 0 | 0 |
| 14 | `com.ashenrealms.rpg.Wp01S4WiringTest` | 16 | 0 | 0 | 0 |
| 15 | `com.ashenrealms.rpg.character.CharacterManagerBatchShutdownTest` | 5 | 0 | 0 | 0 |
| 16 | `com.ashenrealms.rpg.character.Wp04CombatLifecycleTest` | 6 | 0 | 0 | 0 |
| 17 | `com.ashenrealms.rpg.character.Wp04XpConcurrencyTest` | 8 | 0 | 0 | 0 |
| 18 | `com.ashenrealms.rpg.character.Wp04XpProgressionTest` | 8 | 0 | 0 | 0 |
| 19 | `com.ashenrealms.rpg.character.recovery.ArcsMatrixTest` | 22 | 0 | 0 | 0 |
| 20 | `com.ashenrealms.rpg.character.recovery.ArlsMatrixTest` | 18 | 0 | 0 | 0 |
| 21 | `com.ashenrealms.rpg.character.recovery.RecoveryReplayTest` | 23 | 0 | 0 | 0 |
| 22 | `com.ashenrealms.rpg.combat.Wp04CcDrTest` | 5 | 0 | 0 | 0 |
| 23 | `com.ashenrealms.rpg.combat.Wp04CombatBridgeTest` | 8 | 0 | 0 | 0 |
| 24 | `com.ashenrealms.rpg.combat.Wp04CombatClockTest` | 2 | 0 | 0 | 0 |
| 25 | `com.ashenrealms.rpg.combat.Wp04DefensePipelineTest` | 1 | 0 | 0 | 0 |
| 26 | `com.ashenrealms.rpg.combat.Wp04PoiseTest` | 4 | 0 | 0 | 0 |
| 27 | `com.ashenrealms.rpg.combat.Wp04ShieldTest` | 5 | 0 | 0 | 0 |
| 28 | `com.ashenrealms.rpg.database.CharacterBatchBenchmarkAndLifecycleTest` | 2 | 0 | 0 | 0 |
| 29 | `com.ashenrealms.rpg.database.CharacterRepositoryUpdateBatchTest` | 8 | 0 | 0 | 0 |
| 30 | `com.ashenrealms.rpg.database.DatabaseManagerVisibilityTest` | 1 | 0 | 0 | 0 |
| 31 | `com.ashenrealms.rpg.database.Wp01S1JdbcQueryTimeoutInvestigationTest` | 4 | 0 | 0 | 0 |
| 32 | `com.ashenrealms.rpg.database.Wp01S2DatabaseManagerShutdownTest` | 14 | 0 | 0 | 0 |
| 33 | `com.ashenrealms.rpg.hud.HudDomainViewTest` | 6 | 0 | 0 | 0 |
| 34 | `com.ashenrealms.rpg.hud.HudPresentationTest` | 10 | 0 | 0 | 0 |
| 35 | `com.ashenrealms.rpg.hud.VanillaHealthMathTest` | 23 | 0 | 0 | 0 |
| 36 | `com.ashenrealms.rpg.listeners.PaperHudBridgeTest` | 5 | 0 | 0 | 0 |
| 37 | `com.ashenrealms.rpg.listeners.PaperSkillLifecycleTest` | 8 | 0 | 0 | 0 |
| 38 | `com.ashenrealms.rpg.listeners.PaperSkillPipelineTest` | 19 | 0 | 0 | 0 |
| 39 | `com.ashenrealms.rpg.listeners.PlayerConnectionListenerHardeningTest` | 2 | 0 | 0 | 0 |
| 40 | `com.ashenrealms.rpg.listeners.SandboxIsolationAndTelemetryTest` | 3 | 0 | 0 | 0 |
| 41 | `com.ashenrealms.rpg.listeners.SkillExtensionCompositionTest` | 1 | 0 | 0 | 0 |
| 42 | `com.ashenrealms.rpg.listeners.SkillHotbarAdapterTest` | 28 | 0 | 0 | 0 |
| 43 | `com.ashenrealms.rpg.listeners.VanillaIsolationAndCooldownTest` | 3 | 0 | 0 | 0 |
| 44 | `com.ashenrealms.rpg.listeners.Wp04PaperAdapterTest` | 3 | 0 | 0 | 0 |
| 45 | `com.ashenrealms.rpg.skills.CastSettlementTest` | 11 | 0 | 0 | 0 |
| 46 | `com.ashenrealms.rpg.skills.ClassKitsTest` | 152 | 0 | 0 | 0 |
| 47 | `com.ashenrealms.rpg.skills.ClassPassivesTest` | 11 | 0 | 0 | 0 |
| 48 | `com.ashenrealms.rpg.skills.CombatSeamIntegrationTest` | 13 | 0 | 0 | 0 |
| 49 | `com.ashenrealms.rpg.skills.DodgeAdmissionTest` | 7 | 0 | 0 | 0 |
| 50 | `com.ashenrealms.rpg.skills.PvePhaseBridgeTest` | 21 | 0 | 0 | 0 |
| 51 | `com.ashenrealms.rpg.skills.RacialKitsTest` | 15 | 0 | 0 | 0 |
| 52 | `com.ashenrealms.rpg.skills.SkillConfigReaderTest` | 8 | 0 | 0 | 0 |
| 53 | `com.ashenrealms.rpg.skills.SkillCoreTest` | 7 | 0 | 0 | 0 |
| 54 | `com.ashenrealms.rpg.skills.SoloKitsTest` | 10 | 0 | 0 | 0 |
| 55 | `com.ashenrealms.rpg.stats.StatManagerHardeningTest` | 5 | 0 | 0 | 0 |
| 56 | `com.ashenrealms.rpg.stats.Wp04DamageCalculatorTest` | 5 | 0 | 0 | 0 |
| 57 | `com.ashenrealms.rpg.stats.Wp04StatConfigReaderTest` | 4 | 0 | 0 | 0 |
| 58 | `com.ashenrealms.rpg.stats.Wp04StatGrowthTest` | 2 | 0 | 0 | 0 |

## Full Test Identity Manifest (655 Tests)

| # | `classname` | `name` |
|---:|---|---|
| 1 | `com.ashenrealms.rpg.AshenCommandTest` | `profileFormattingContainsRaceClassLevelAndStats` |
| 2 | `com.ashenrealms.rpg.AshenCommandTest` | `adminInfoForOfflinePlayerDoesNotPopulateStatCache` |
| 3 | `com.ashenrealms.rpg.AshenCommandTest` | `adminCanExecuteAshenAdminHelp` |
| 4 | `com.ashenrealms.rpg.AshenCommandTest` | `adminResetRequiresConfirmationAndValidatesParameters` |
| 5 | `com.ashenrealms.rpg.AshenCommandTest` | `adminInfoReportsStatsCalculationFailureCleanly` |
| 6 | `com.ashenrealms.rpg.AshenCommandTest` | `nonAdminCannotExecuteAshenAdmin` |
| 7 | `com.ashenrealms.rpg.AshenCommandTest` | `adminResourceCommandModifiesLoadedPlayerAndRejectsNonAdmin` |
| 8 | `com.ashenrealms.rpg.AshenRPGTest` | `pluginExtendsJavaPlugin` |
| 9 | `com.ashenrealms.rpg.AshenRPGTest` | `sqliteJdbcDriverIsAvailable` |
| 10 | `com.ashenrealms.rpg.AshenRPGTest` | `pluginYmlIsPresentAndFiltered` |
| 11 | `com.ashenrealms.rpg.CharacterManagerProgressionTest` | `fullMilestone1LifecycleAndAsyncWorkerThread` |
| 12 | `com.ashenrealms.rpg.CharacterManagerProgressionTest` | `basicStatsApplyRacialPassivesAccurately` |
| 13 | `com.ashenrealms.rpg.CharacterManagerProgressionTest` | `disconnectMidAsyncWriteAndShutdownFlushDoNotLoseData` |
| 14 | `com.ashenrealms.rpg.CharacterManagerProgressionTest` | `concurrentTwoPlayersAndRapidSpamClicksMaintainStrictIntegrity` |
| 15 | `com.ashenrealms.rpg.CharacterManagerProgressionTest` | `adminSetClassRespectsRaceInvariant` |
| 16 | `com.ashenrealms.rpg.CharacterManagerProgressionTest` | `tutorialCompletionReplacesCachedSnapshotWithoutMutatingReaders` |
| 17 | `com.ashenrealms.rpg.DatabaseAndRepositoryTest` | `tutorialUpdatePreservesExistingCompletedQuests` |
| 18 | `com.ashenrealms.rpg.DatabaseAndRepositoryTest` | `repositoryPersistsByUuidPreventsDuplicatesAndSurvivesReopen` |
| 19 | `com.ashenrealms.rpg.DatabaseAndRepositoryTest` | `migrationCreatesAllBlueprintTablesAndIsIdempotent` |
| 20 | `com.ashenrealms.rpg.DatabaseAndRepositoryTest` | `failedMigrationRollsBackAndDoesNotLeakOpenConnection` |
| 21 | `com.ashenrealms.rpg.DatabaseAndRepositoryTest` | `invalidDatabaseLocationAndPostShutdownCallsFailSafely` |
| 22 | `com.ashenrealms.rpg.GuiSecurityTest` | `classGuiMapsExactFourSlotsAndRejectsBorderSlots` |
| 23 | `com.ashenrealms.rpg.GuiSecurityTest` | `guiClickFilterBlocksShiftDoubleNumberKeySwapAndDropClicks` |
| 24 | `com.ashenrealms.rpg.GuiSecurityTest` | `raceGuiMapsExactSevenSlotsAndRejectsBorderSlots` |
| 25 | `com.ashenrealms.rpg.Milestone21IntegrationTest` | `milestone1DatabaseLoadsUntouchedAndIntegratesWithStatAndResourceFoundations` |
| 26 | `com.ashenrealms.rpg.RaceAndClassModifierTest` | `verifiesAllFourClassesAndSafeNullHandling` |
| 27 | `com.ashenrealms.rpg.RaceAndClassModifierTest` | `verifiesAllSevenRacesAndExactBlueprintModifiers` |
| 28 | `com.ashenrealms.rpg.RaceAndClassModifierTest` | `raceAndClassModifiersNeverDoubleStackAcrossRecalculations` |
| 29 | `com.ashenrealms.rpg.RaceAndClassTest` | `invalidRaceIdsAreRejected` |
| 30 | `com.ashenrealms.rpg.RaceAndClassTest` | `invalidClassIdsAreRejected` |
| 31 | `com.ashenrealms.rpg.RaceAndClassTest` | `exactSevenRacesMatchBlueprint` |
| 32 | `com.ashenrealms.rpg.RaceAndClassTest` | `exactFourClassesMatchBlueprint` |
| 33 | `com.ashenrealms.rpg.ResourceFoundationTest` | `rejectsInvalidAmountsBoundaryCasesAndFiresObserverListeners` |
| 34 | `com.ashenrealms.rpg.ResourceFoundationTest` | `maxResourceChangesApplyClampPolicyAndNeverAutoRefillOnReloginOrRecalc` |
| 35 | `com.ashenrealms.rpg.ResourceFoundationTest` | `preserveRatioPolicyScalesCurrentProportionally` |
| 36 | `com.ashenrealms.rpg.ResourceFoundationTest` | `createsValidResourcesAndConsumesRestoresWithinBounds` |
| 37 | `com.ashenrealms.rpg.ResourcePersistenceStabilityTest` | `c1OnlineMutationSupersedesOlderOfflineRetryBackoffAndSavesImmediately` |
| 38 | `com.ashenrealms.rpg.ResourcePersistenceStabilityTest` | `d1WorkerTimeoutReportsFailureAndExportsRecoverySnapshot` |
| 39 | `com.ashenrealms.rpg.ResourcePersistenceStabilityTest` | `d1RecoveryFileWriteFailureDoesNotMaskDatabaseErrorAndLeavesRecordSafe` |
| 40 | `com.ashenrealms.rpg.ResourcePersistenceStabilityTest` | `a1LogoutDuringAsyncLoadLeavesZeroOrphanedEntries` |
| 41 | `com.ashenrealms.rpg.ResourcePersistenceStabilityTest` | `d1InterruptedShutdownReportsFailureAndPreservesInterruptFlag` |
| 42 | `com.ashenrealms.rpg.ResourcePersistenceStabilityTest` | `a1RapidLogoutAndReloginPreservesNewestSessionAndBlocksOldCallback` |
| 43 | `com.ashenrealms.rpg.ResourcePersistenceStabilityTest` | `c1ExponentialBackoffAndMaxDelayCap` |
| 44 | `com.ashenrealms.rpg.ResourcePersistenceStabilityTest` | `a2ExistingCharacterDbFailureBlocksFallbackAndDisallowsMutations` |
| 45 | `com.ashenrealms.rpg.ResourcePersistenceStabilityTest` | `d1ConnectionCloseFailureReportsNotClean` |
| 46 | `com.ashenrealms.rpg.ResourcePersistenceStabilityTest` | `b1ConcurrentSnapshotCannotObserveNewResourceWithOldVersion` |
| 47 | `com.ashenrealms.rpg.ResourcePersistenceStabilityTest` | `d1NormalShutdownFlushesDirtyResourcesAndReportsClean` |
| 48 | `com.ashenrealms.rpg.ResourcePersistenceStabilityTest` | `b1NewerMutationRemainsDirtyAfterOlderSnapshotCommits` |
| 49 | `com.ashenrealms.rpg.ResourcePersistenceStabilityTest` | `c1SuccessfulRetryRemovesPendingRecord` |
| 50 | `com.ashenrealms.rpg.ResourcePersistenceStabilityTest` | `d1ShutdownResultIsNeverCleanIfAnyMandatoryStepFails` |
| 51 | `com.ashenrealms.rpg.ResourcePersistenceStabilityTest` | `c1SingleFailingUuidNeverBlocksOtherPlayersInSameFlushBatch` |
| 52 | `com.ashenrealms.rpg.ResourcePersistenceStabilityTest` | `c1NewerSnapshotReplacesOlderPendingRetryRecord` |
| 53 | `com.ashenrealms.rpg.ResourcePersistenceStabilityTest` | `a2SessionInvalidatedMidJoinLeavesNoActiveResourceSession` |
| 54 | `com.ashenrealms.rpg.ResourcePersistenceStabilityTest` | `d1SaveAllBlockingSqlExceptionPreservesStateAndWritesRecoveryLog` |
| 55 | `com.ashenrealms.rpg.ResourcePersistenceStabilityTest` | `a2DatabaseRecoveryAllowsReconnectAfterPreviousJoinFailure` |
| 56 | `com.ashenrealms.rpg.ResourcePersistenceStabilityTest` | `a2BrandNewPlayerWithoutRaceGetsNewPreRaceOutcomeWithoutTouchingDb` |
| 57 | `com.ashenrealms.rpg.ResourcePersistenceStabilityTest` | `c1StopsRetryingAfterMaxAttemptsAndExportsToDeadLetter` |
| 58 | `com.ashenrealms.rpg.ResourcePersistenceStabilityTest` | `d1WorkerHoldingConnectionLockDoesNotBlockMainThreadIndefinitely` |
| 59 | `com.ashenrealms.rpg.ResourcePersistenceStabilityTest` | `a2ExistingCharacterLoadsAndRestoresPersistedResources` |
| 60 | `com.ashenrealms.rpg.ResourcePersistenceStabilityTest` | `c1RecoveryRecordContainsUuidResourcesVersionTimestampAttemptsAndReason` |
| 61 | `com.ashenrealms.rpg.ResourcePersistenceStabilityTest` | `b1FailedConsumeRestoreOrUnchangedSetMaxNeverAdvancesVersion` |
| 62 | `com.ashenrealms.rpg.ResourcePersistenceStabilityTest` | `c1DoesNotRetryBeforeNextRetryAt` |
| 63 | `com.ashenrealms.rpg.ResourcePersistenceTest` | `firstTimeCharacterResourceInitialization` |
| 64 | `com.ashenrealms.rpg.ResourcePersistenceTest` | `concurrentPlayerSaveOperations` |
| 65 | `com.ashenrealms.rpg.ResourcePersistenceTest` | `loadAllFourResources` |
| 66 | `com.ashenrealms.rpg.ResourcePersistenceTest` | `maxResourceDecreaseClampsCurrentAndPersists` |
| 67 | `com.ashenrealms.rpg.ResourcePersistenceTest` | `repeatedSaveOperationsSkipCleanAndPreventStaleOverwrite` |
| 68 | `com.ashenrealms.rpg.ResourcePersistenceTest` | `maxResourceIncreasePreservesCurrent` |
| 69 | `com.ashenrealms.rpg.ResourcePersistenceTest` | `corruptedStoredValuesAreSanitizedSafely` |
| 70 | `com.ashenrealms.rpg.ResourcePersistenceTest` | `databaseWriteFailureKeepsDirtyStateAndRetries` |
| 71 | `com.ashenrealms.rpg.ResourcePersistenceTest` | `saveAllFourResources` |
| 72 | `com.ashenrealms.rpg.ResourcePersistenceTest` | `restartPersistenceAcrossDatabaseReopen` |
| 73 | `com.ashenrealms.rpg.ResourcePersistenceTest` | `logoutAndReloginPersistence` |
| 74 | `com.ashenrealms.rpg.ResourcePersistenceTest` | `migrationV1ToV2PreservesExistingMilestone1Records` |
| 75 | `com.ashenrealms.rpg.ResourcePostPatchSafetyTest` | `c1PlayerReconnectReceivesLatestPendingSnapshotWhenRecoveryLogFails` |
| 76 | `com.ashenrealms.rpg.ResourcePostPatchSafetyTest` | `d1InterruptedShutdownWithActiveWorkerUsesDeferredClose` |
| 77 | `com.ashenrealms.rpg.ResourcePostPatchSafetyTest` | `c1TryLockIoExceptionFailsClosedWithoutPoisoningOrEvicting` |
| 78 | `com.ashenrealms.rpg.ResourcePostPatchSafetyTest` | `c1DifferentPathsDoNotShareUnnecessaryLock` |
| 79 | `com.ashenrealms.rpg.ResourcePostPatchSafetyTest` | `c1UnloadRetryExhaustedDoesNotPerformFileIoInsideMapCompute` |
| 80 | `com.ashenrealms.rpg.ResourcePostPatchSafetyTest` | `d1DoubleInterruptedShutdownWhenIdleStillClosesConnection` |
| 81 | `com.ashenrealms.rpg.ResourcePostPatchSafetyTest` | `d1WorkerUnblockingAfterTimeoutClosesConnectionDeferred` |
| 82 | `com.ashenrealms.rpg.ResourcePostPatchSafetyTest` | `c1RecoveryLogRejectsRecordThatWouldExceedMaxBytes` |
| 83 | `com.ashenrealms.rpg.ResourcePostPatchSafetyTest` | `c1RecoveryLogResetsCapWarningAfterFileCleared` |
| 84 | `com.ashenrealms.rpg.ResourcePostPatchSafetyTest` | `d1CharacterManagerShutdownHonorsShutdownLockTimeout` |
| 85 | `com.ashenrealms.rpg.ResourcePostPatchSafetyTest` | `c1FileChannelOpenFailureFailsClosedWithoutPoisoning` |
| 86 | `com.ashenrealms.rpg.ResourcePostPatchSafetyTest` | `d1InitializeRuntimeExceptionReleasesOwnership` |
| 87 | `com.ashenrealms.rpg.ResourcePostPatchSafetyTest` | `c1PoisonedLogNeverEvictsPendingSnapshot` |
| 88 | `com.ashenrealms.rpg.ResourcePostPatchSafetyTest` | `d1InitializeFailureDoesNotLeakConnectionOrFileLock` |
| 89 | `com.ashenrealms.rpg.ResourcePostPatchSafetyTest` | `d1InterruptedShutdownNeverReleasesOwnershipEarly` |
| 90 | `com.ashenrealms.rpg.ResourcePostPatchSafetyTest` | `c1ConcurrentAppendMultipleThreadsMaintainsExactCapAndValidCrc` |
| 91 | `com.ashenrealms.rpg.ResourcePostPatchSafetyTest` | `c1RecoveryLogExactCapDoesNotEvictPendingRetryRecord` |
| 92 | `com.ashenrealms.rpg.ResourcePostPatchSafetyTest` | `c1SameJvmOverlappingFileLockExceptionFailsClosedWithoutCorruptingLock` |
| 93 | `com.ashenrealms.rpg.ResourcePostPatchSafetyTest` | `c1OnlinePlayerExhaustedVersionDoesNotLoopDeadLetterInfinitely` |
| 94 | `com.ashenrealms.rpg.ResourcePostPatchSafetyTest` | `c1RecoveryLogIoExceptionPreservesPendingRetryUntilRecovery` |
| 95 | `com.ashenrealms.rpg.ResourcePostPatchSafetyTest` | `c1RecoveryLogRemainsUsableAfterSuccessfulRollback` |
| 96 | `com.ashenrealms.rpg.ResourcePostPatchSafetyTest` | `c1CrossProcessTryLockNullPreventsAppendAndSucceedsAfterRelease` |
| 97 | `com.ashenrealms.rpg.ResourcePostPatchSafetyTest` | `c1NullRecoveryLogRetainsExhaustedSnapshot` |
| 98 | `com.ashenrealms.rpg.ResourcePostPatchSafetyTest` | `c1TwoInstancesConcurrentAppendMaintainsValidRecords` |
| 99 | `com.ashenrealms.rpg.ResourcePostPatchSafetyTest` | `d1SecondDatabaseManagerAllowedAfterOldWorkerDeferredCloseCompletes` |
| 100 | `com.ashenrealms.rpg.ResourcePostPatchSafetyTest` | `c1TwoInstancesSameCanonicalPathSerializeWrites` |
| 101 | `com.ashenrealms.rpg.ResourcePostPatchSafetyTest` | `c1TwoInstancesNeverRollbackEachOthersRecords` |
| 102 | `com.ashenrealms.rpg.ResourcePostPatchSafetyTest` | `d1SecondDatabaseManagerRejectedWhileOldWorkerStillHoldsDb` |
| 103 | `com.ashenrealms.rpg.ResourcePostPatchSafetyTest` | `c1NewerSnapshotNotEvictedByOlderDeadLetterExport` |
| 104 | `com.ashenrealms.rpg.ResourcePostPatchSafetyTest` | `d1FailedConnectionCloseRetainsOwnershipGuard` |
| 105 | `com.ashenrealms.rpg.ResourcePostPatchSafetyTest` | `c1PoisonedRecoveryLogRejectsSubsequentAppend` |
| 106 | `com.ashenrealms.rpg.ResourcePostPatchSafetyTest` | `c1RollbackFailurePoisonsRecoveryLog` |
| 107 | `com.ashenrealms.rpg.ResourcePostPatchSafetyTest` | `d1InitializeCleanupFailureRemainsFailClosed` |
| 108 | `com.ashenrealms.rpg.StatFoundationTest` | `baseStatsCanBeUpdatedSafelyAndDistinguishedFromFinalStats` |
| 109 | `com.ashenrealms.rpg.StatFoundationTest` | `createsValidCharacterStatsAndReadsAllNineStats` |
| 110 | `com.ashenrealms.rpg.StatFoundationTest` | `yamlConfigsLoadCleanlyAndFallbackSafelyOnInvalidValues` |
| 111 | `com.ashenrealms.rpg.StatFoundationTest` | `statManagerHandlesMissingRaceClassAndRepeatedRecalculation` |
| 112 | `com.ashenrealms.rpg.StatFoundationTest` | `rejectsInvalidValuesAndHandlesOverflowClamping` |
| 113 | `com.ashenrealms.rpg.StatFoundationTest` | `appliesFlatThenPercentInExactOrderWithoutDoubleStacking` |
| 114 | `com.ashenrealms.rpg.Wp01S4WiringTest` | `t17_c_appliedLedgerHitNeverReadsPlayers` |
| 115 | `com.ashenrealms.rpg.Wp01S4WiringTest` | `t09_1_restartRestoresOnlyNewerResources` |
| 116 | `com.ashenrealms.rpg.Wp01S4WiringTest` | `t17_b_distinctWriteTimeWithIdenticalPayloadAt1000` |
| 117 | `com.ashenrealms.rpg.Wp01S4WiringTest` | `t11_1_failedCharacterFlushReplayedBeforeLoad` |
| 118 | `com.ashenrealms.rpg.Wp01S4WiringTest` | `t36_a_partialRowsReplayOnlyC` |
| 119 | `com.ashenrealms.rpg.Wp01S4WiringTest` | `t31_a_resourcesClearedAndCharacterExported` |
| 120 | `com.ashenrealms.rpg.Wp01S4WiringTest` | `t36_b_ambiguousCRemainsForReview` |
| 121 | `com.ashenrealms.rpg.Wp01S4WiringTest` | `t16_a_identicalSnapshotAt2000` |
| 122 | `com.ashenrealms.rpg.Wp01S4WiringTest` | `t05_1_bothFailuresPreserveState` |
| 123 | `com.ashenrealms.rpg.Wp01S4WiringTest` | `t17_d_clockAnomalyBlocksReplay` |
| 124 | `com.ashenrealms.rpg.Wp01S4WiringTest` | `t16_b_olderPayloadQuarantined` |
| 125 | `com.ashenrealms.rpg.Wp01S4WiringTest` | `t17_a_newerPayloadHeuristicallyApplied` |
| 126 | `com.ashenrealms.rpg.Wp01S4WiringTest` | `t10_1_cancelTimerBeforeDrain` |
| 127 | `com.ashenrealms.rpg.Wp01S4WiringTest` | `t36_c_partialRowsAndExportIoFailure` |
| 128 | `com.ashenrealms.rpg.Wp01S4WiringTest` | `t12_1_survivingWorkerIsSoleCloseOwner` |
| 129 | `com.ashenrealms.rpg.Wp01S4WiringTest` | `t31_b_resourcesClearedButCharacterExportFailed` |
| 130 | `com.ashenrealms.rpg.character.CharacterManagerBatchShutdownTest` | `qa07_budgetCutoffExportsRemainingChunksWithoutDataLoss` |
| 131 | `com.ashenrealms.rpg.character.CharacterManagerBatchShutdownTest` | `qa07_midChunkTriggerExportsOnlyFailedRowAndReplaysCleanly` |
| 132 | `com.ashenrealms.rpg.character.CharacterManagerBatchShutdownTest` | `qa06_staleSessionAndDeathPenaltyIsolationBeforeShutdown` |
| 133 | `com.ashenrealms.rpg.character.CharacterManagerBatchShutdownTest` | `qa05_flushForShutdownUsesUpdateBatchAcrossMultipleChunksAndPreservesUnloadPlayer` |
| 134 | `com.ashenrealms.rpg.character.CharacterManagerBatchShutdownTest` | `qa08_workerTimeoutSkipsFinalPersistenceAndPreservesFailClosed` |
| 135 | `com.ashenrealms.rpg.character.Wp04CombatLifecycleTest` | `restorePurgesEffectsRefillsAllFourPoolsAndResolvesFloorFallbacks` |
| 136 | `com.ashenrealms.rpg.character.Wp04CombatLifecycleTest` | `realStatObserverQueuesWorkerAndValidatesEnabledEpochAndOnlineOnMain` |
| 137 | `com.ashenrealms.rpg.character.Wp04CombatLifecycleTest` | `ambiguousWriteDuringDisableLogsAndDoesNotRetryOrPublish` |
| 138 | `com.ashenrealms.rpg.character.Wp04CombatLifecycleTest` | `zeroXpAndSqliteFailureDoNotReportASecondSuccessfulPenalty` |
| 139 | `com.ashenrealms.rpg.character.Wp04CombatLifecycleTest` | `duplicateLethalPaperDeathAndAliveRejoinChargeExactlyOnce` |
| 140 | `com.ashenrealms.rpg.character.Wp04CombatLifecycleTest` | `causeMatrixChargesPveEnvironmentAndWipeButExemptsDuelArenaAndSafe` |
| 141 | `com.ashenrealms.rpg.character.Wp04XpConcurrencyTest` | `workerNotifiesAndMainDispatcherRejectsOfflineAndNewEpoch` |
| 142 | `com.ashenrealms.rpg.character.Wp04XpConcurrencyTest` | `gainQuitRejoinBeforeCommit` |
| 143 | `com.ashenrealms.rpg.character.Wp04XpConcurrencyTest` | `consecutiveAcceptedGainsReadLatestRow` |
| 144 | `com.ashenrealms.rpg.character.Wp04XpConcurrencyTest` | `gainQuitRejoinBeforePublish` |
| 145 | `com.ashenrealms.rpg.character.Wp04XpConcurrencyTest` | `replacementWithPriorSnapshotRefreshesFromCommittedRow` |
| 146 | `com.ashenrealms.rpg.character.Wp04XpConcurrencyTest` | `offlineUnloadCannotOverwriteAcceptedGain` |
| 147 | `com.ashenrealms.rpg.character.Wp04XpConcurrencyTest` | `penaltyQuitRejoinBeforeCommit` |
| 148 | `com.ashenrealms.rpg.character.Wp04XpConcurrencyTest` | `penaltyQuitRejoinBeforePublish` |
| 149 | `com.ashenrealms.rpg.character.Wp04XpProgressionTest` | `missingRowAndAbortedUpdatesNeverPublishAndPenaltyCanRetry` |
| 150 | `com.ashenrealms.rpg.character.Wp04XpProgressionTest` | `integerPenaltyIsCopyOnWriteAndDeduplicatedAcrossReconnect` |
| 151 | `com.ashenrealms.rpg.character.Wp04XpProgressionTest` | `zeroXpPenaltyClaimsDeathWithoutWriting` |
| 152 | `com.ashenrealms.rpg.character.Wp04XpProgressionTest` | `legacyLevelAboveCapKeepsLevelAndDropsResidualXp` |
| 153 | `com.ashenrealms.rpg.character.Wp04XpProgressionTest` | `zeroNegativeAndOverflowDoNotWriteOrPublish` |
| 154 | `com.ashenrealms.rpg.character.Wp04XpProgressionTest` | `curveMatchesSignedAnchors` |
| 155 | `com.ashenrealms.rpg.character.Wp04XpProgressionTest` | `offlineCalculationLeavesStatsCacheAndListenersUntouched` |
| 156 | `com.ashenrealms.rpg.character.Wp04XpProgressionTest` | `gainsCrossSingleAndMultipleThresholdsAndDiscardAtCap` |
| 157 | `com.ashenrealms.rpg.character.recovery.ArcsMatrixTest` | `t34_a1_badHeaders` |
| 158 | `com.ashenrealms.rpg.character.recovery.ArcsMatrixTest` | `t34_e3_competingStates` |
| 159 | `com.ashenrealms.rpg.character.recovery.ArcsMatrixTest` | `t34_f3_staleBackup` |
| 160 | `com.ashenrealms.rpg.character.recovery.ArcsMatrixTest` | `t34_a2_allocationGate` |
| 161 | `com.ashenrealms.rpg.character.recovery.ArcsMatrixTest` | `t34_c3a_published` |
| 162 | `com.ashenrealms.rpg.character.recovery.ArcsMatrixTest` | `t34_c1_promoteNew` |
| 163 | `com.ashenrealms.rpg.character.recovery.ArcsMatrixTest` | `t34_f2_restore` |
| 164 | `com.ashenrealms.rpg.character.recovery.ArcsMatrixTest` | `t34_f4_scenario` |
| 165 | `com.ashenrealms.rpg.character.recovery.ArcsMatrixTest` | `t34_d2_terminalDamage` |
| 166 | `com.ashenrealms.rpg.character.recovery.ArcsMatrixTest` | `t34_e1_sameState` |
| 167 | `com.ashenrealms.rpg.character.recovery.ArcsMatrixTest` | `t34_e4_previousIntegrity` |
| 168 | `com.ashenrealms.rpg.character.recovery.ArcsMatrixTest` | `t34_a3_stageAbort` |
| 169 | `com.ashenrealms.rpg.character.recovery.ArcsMatrixTest` | `t34_f1_phaseTwoAbort` |
| 170 | `com.ashenrealms.rpg.character.recovery.ArcsMatrixTest` | `t34_d3b_quarantineDedup` |
| 171 | `com.ashenrealms.rpg.character.recovery.ArcsMatrixTest` | `t34_e2_previousFallback` |
| 172 | `com.ashenrealms.rpg.character.recovery.ArcsMatrixTest` | `t34_c3b_published` |
| 173 | `com.ashenrealms.rpg.character.recovery.ArcsMatrixTest` | `t34_c2_rollbackBoundaries` |
| 174 | `com.ashenrealms.rpg.character.recovery.ArcsMatrixTest` | `t34_d1_retention` |
| 175 | `com.ashenrealms.rpg.character.recovery.ArcsMatrixTest` | `t34_b1_restore` |
| 176 | `com.ashenrealms.rpg.character.recovery.ArcsMatrixTest` | `t34_b3_phaseTwoAbort` |
| 177 | `com.ashenrealms.rpg.character.recovery.ArcsMatrixTest` | `t34_b2_stageAmbiguous` |
| 178 | `com.ashenrealms.rpg.character.recovery.ArcsMatrixTest` | `t34_d3a_quarantineCollision` |
| 179 | `com.ashenrealms.rpg.character.recovery.ArlsMatrixTest` | `t38_d3b_quarantineDedup` |
| 180 | `com.ashenrealms.rpg.character.recovery.ArlsMatrixTest` | `t38_e2_previousFallback` |
| 181 | `com.ashenrealms.rpg.character.recovery.ArlsMatrixTest` | `t38_d3a_quarantineCollision` |
| 182 | `com.ashenrealms.rpg.character.recovery.ArlsMatrixTest` | `t38_b3_restore` |
| 183 | `com.ashenrealms.rpg.character.recovery.ArlsMatrixTest` | `t38_c3b_published` |
| 184 | `com.ashenrealms.rpg.character.recovery.ArlsMatrixTest` | `t38_b1_phaseTwoAbort` |
| 185 | `com.ashenrealms.rpg.character.recovery.ArlsMatrixTest` | `t38_d1_retention` |
| 186 | `com.ashenrealms.rpg.character.recovery.ArlsMatrixTest` | `t38_a1_badHeaders` |
| 187 | `com.ashenrealms.rpg.character.recovery.ArlsMatrixTest` | `t38_a2_allocationGate` |
| 188 | `com.ashenrealms.rpg.character.recovery.ArlsMatrixTest` | `t38_e4_previousIntegrity` |
| 189 | `com.ashenrealms.rpg.character.recovery.ArlsMatrixTest` | `t38_d2_terminalDamage` |
| 190 | `com.ashenrealms.rpg.character.recovery.ArlsMatrixTest` | `t38_b2_restore` |
| 191 | `com.ashenrealms.rpg.character.recovery.ArlsMatrixTest` | `t38_e3_competingStates` |
| 192 | `com.ashenrealms.rpg.character.recovery.ArlsMatrixTest` | `t38_c3a_published` |
| 193 | `com.ashenrealms.rpg.character.recovery.ArlsMatrixTest` | `t38_c1_promoteNew` |
| 194 | `com.ashenrealms.rpg.character.recovery.ArlsMatrixTest` | `t38_a3_stageAbort` |
| 195 | `com.ashenrealms.rpg.character.recovery.ArlsMatrixTest` | `t38_e1_sameState` |
| 196 | `com.ashenrealms.rpg.character.recovery.ArlsMatrixTest` | `t38_c2_rollbackBoundaries` |
| 197 | `com.ashenrealms.rpg.character.recovery.RecoveryReplayTest` | `t38_f2_compactedLedgerConflictsWithSource` |
| 198 | `com.ashenrealms.rpg.character.recovery.RecoveryReplayTest` | `t38_f1_compactedLedgerLookupByIdentity` |
| 199 | `com.ashenrealms.rpg.character.recovery.RecoveryReplayTest` | `t15_a_repeatedReplay` |
| 200 | `com.ashenrealms.rpg.character.recovery.RecoveryReplayTest` | `t15_b_tiedAndDecreasingSequence` |
| 201 | `com.ashenrealms.rpg.character.recovery.RecoveryReplayTest` | `t18_1_exportFailureFlagsAffectedUuid` |
| 202 | `com.ashenrealms.rpg.character.recovery.RecoveryReplayTest` | `t37_5_partialTailAndCorruptMiddle` |
| 203 | `com.ashenrealms.rpg.character.recovery.RecoveryReplayTest` | `t28_c_1_successiveRestarts` |
| 204 | `com.ashenrealms.rpg.character.recovery.RecoveryReplayTest` | `t28_a_1_commitBeforeLedger` |
| 205 | `com.ashenrealms.rpg.character.recovery.RecoveryReplayTest` | `t30_a_salvageOnlyVerifiedThirdFrame` |
| 206 | `com.ashenrealms.rpg.character.recovery.RecoveryReplayTest` | `t14_1_partialTailReplaysPrefix` |
| 207 | `com.ashenrealms.rpg.character.recovery.RecoveryReplayTest` | `t19_1_cleanupRequiresCommit` |
| 208 | `com.ashenrealms.rpg.character.recovery.RecoveryReplayTest` | `t37_1_identicalLedgerDuplicates` |
| 209 | `com.ashenrealms.rpg.character.recovery.RecoveryReplayTest` | `t37_2_conflictingLedgerEntries` |
| 210 | `com.ashenrealms.rpg.character.recovery.RecoveryReplayTest` | `t30_n1_noiseMarker` |
| 211 | `com.ashenrealms.rpg.character.recovery.RecoveryReplayTest` | `t38_f3_compactedLedgerMiddleCorruption` |
| 212 | `com.ashenrealms.rpg.character.recovery.RecoveryReplayTest` | `t37_4_orphanLedgerEntrySurvivesCleanup` |
| 213 | `com.ashenrealms.rpg.character.recovery.RecoveryReplayTest` | `t30_n2_crcValidIdentityMismatch` |
| 214 | `com.ashenrealms.rpg.character.recovery.RecoveryReplayTest` | `t37_3_orderIndependentLedgerAndClockAnomaly` |
| 215 | `com.ashenrealms.rpg.character.recovery.RecoveryReplayTest` | `t13_1_invalidCrcIsQuarantined` |
| 216 | `com.ashenrealms.rpg.character.recovery.RecoveryReplayTest` | `t30_n3_invalidPayloadOrSequence` |
| 217 | `com.ashenrealms.rpg.character.recovery.RecoveryReplayTest` | `t29_1_equalTimestampDifferentPayload` |
| 218 | `com.ashenrealms.rpg.character.recovery.RecoveryReplayTest` | `t28_b_1_ledgerBeforeCleanup` |
| 219 | `com.ashenrealms.rpg.character.recovery.RecoveryReplayTest` | `t15_c_preserveSequenceAndSidecarAcrossCompaction` |
| 220 | `com.ashenrealms.rpg.combat.Wp04CcDrTest` | `hardAndRootShareFourTiersAndRejectedHitsDoNotExtendImmunity` |
| 221 | `com.ashenrealms.rpg.combat.Wp04CcDrTest` | `fixedWindowResetsAtTwelveSecondsAcrossClockWrap` |
| 222 | `com.ashenrealms.rpg.combat.Wp04CcDrTest` | `staleSessionCannotConsumeTiersOrClearNewSlow` |
| 223 | `com.ashenrealms.rpg.combat.Wp04CcDrTest` | `bossConversionAndKnockbackDoNotConsumeHardTiers` |
| 224 | `com.ashenrealms.rpg.combat.Wp04CcDrTest` | `strongestSlowFallsBackAtExpiryAndLeavesHardTiersIntact` |
| 225 | `com.ashenrealms.rpg.combat.Wp04CombatBridgeTest` | `iframeFiltersOnlyEligibleHitsAndPreservesVanillaBoundary` |
| 226 | `com.ashenrealms.rpg.combat.Wp04CombatBridgeTest` | `bondSplitsBeforeRecipientArmorAndCannotReenter` |
| 227 | `com.ashenrealms.rpg.combat.Wp04CombatBridgeTest` | `swapAndDoubleShiftShareCostAndClockBoundaries` |
| 228 | `com.ashenrealms.rpg.combat.Wp04CombatBridgeTest` | `staminaThresholdAndYawOnlyMotionPreserveFallDistance` |
| 229 | `com.ashenrealms.rpg.combat.Wp04CombatBridgeTest` | `saturatedLossHasOneLethalEdgeAndPreservesSkillCosts` |
| 230 | `com.ashenrealms.rpg.combat.Wp04CombatBridgeTest` | `delayedTickAndQuitCallbacksCannotCrossSessions` |
| 231 | `com.ashenrealms.rpg.combat.Wp04CombatBridgeTest` | `environmentalDamageUsesMaxHpAndSkipsMissedPeriods` |
| 232 | `com.ashenrealms.rpg.combat.Wp04CombatBridgeTest` | `shieldPoiseAndControlUseRealPoolsAndRefillAtExpiry` |
| 233 | `com.ashenrealms.rpg.combat.Wp04CombatClockTest` | `deadlinesSurviveWrapAndDelayedObservation` |
| 234 | `com.ashenrealms.rpg.combat.Wp04CombatClockTest` | `iframeExpiresAt400MillisecondsAtEitherTickRate` |
| 235 | `com.ashenrealms.rpg.combat.Wp04DefensePipelineTest` | `calculatedHitSpendsOnlyUnshieldedHpAndAlwaysReachesPoise` |
| 236 | `com.ashenrealms.rpg.combat.Wp04PoiseTest` | `rejectsInvalidLossAndImpact` |
| 237 | `com.ashenrealms.rpg.combat.Wp04PoiseTest` | `coverageAndHyperArmorApplyOnlyOneReduction` |
| 238 | `com.ashenrealms.rpg.combat.Wp04PoiseTest` | `breakDurationVulnerabilityInterruptRefillAndImmunityEdges` |
| 239 | `com.ashenrealms.rpg.combat.Wp04PoiseTest` | `missingOrNonCrossingLossAndStaleCallbacksCannotStagger` |
| 240 | `com.ashenrealms.rpg.combat.Wp04ShieldTest` | `allOperationsDropExpiredLayersAtExactDeadline` |
| 241 | `com.ashenrealms.rpg.combat.Wp04ShieldTest` | `reconnectClearsOldLayersAndIgnoresStaleTokensEvenAfterAbsorb` |
| 242 | `com.ashenrealms.rpg.combat.Wp04ShieldTest` | `rejectsInvalidGrantsDamageAndSessionTokens` |
| 243 | `com.ashenrealms.rpg.combat.Wp04ShieldTest` | `shortestExpiryWinsAndEqualExpiryUsesGrantFifoAcrossWrap` |
| 244 | `com.ashenrealms.rpg.combat.Wp04ShieldTest` | `refreshExtendsExpiryAndOnlyGrantIncrementUsesCapacity` |
| 245 | `com.ashenrealms.rpg.database.CharacterBatchBenchmarkAndLifecycleTest` | `qa09_sqliteBenchmarkPerRowVsUpdateBatchAcross1To200Rows` |
| 246 | `com.ashenrealms.rpg.database.CharacterBatchBenchmarkAndLifecycleTest` | `qa10_pluginShutdownLifecycleAndSqliteIntegrityAcrossRestart` |
| 247 | `com.ashenrealms.rpg.database.CharacterRepositoryUpdateBatchTest` | `qa02_missingRowTriggersFallbackAndReturnsMissingRowFailure` |
| 248 | `com.ashenrealms.rpg.database.CharacterRepositoryUpdateBatchTest` | `qa04_wp01T36PartialSalvageSemantics` |
| 249 | `com.ashenrealms.rpg.database.CharacterRepositoryUpdateBatchTest` | `qa01_invalidChunkSizeThrows` |
| 250 | `com.ashenrealms.rpg.database.CharacterRepositoryUpdateBatchTest` | `qa03_midChunkSqlTriggerRollsBackAndRestoresAutoCommitFalse` |
| 251 | `com.ashenrealms.rpg.database.CharacterRepositoryUpdateBatchTest` | `qa04_allRowsMissingReturnsZeroCommittedWithoutThrowing` |
| 252 | `com.ashenrealms.rpg.database.CharacterRepositoryUpdateBatchTest` | `qa03_midChunkSqlTriggerRollsBackAndRestoresAutoCommitTrue` |
| 253 | `com.ashenrealms.rpg.database.CharacterRepositoryUpdateBatchTest` | `qa02_statementSuccessNoInfoAcceptedAndExecuteFailedTriggersFallback` |
| 254 | `com.ashenrealms.rpg.database.CharacterRepositoryUpdateBatchTest` | `qa01_chunkBoundariesAndColumnFidelity` |
| 255 | `com.ashenrealms.rpg.database.DatabaseManagerVisibilityTest` | `executeSyncIsNotPublicApi` |
| 256 | `com.ashenrealms.rpg.database.Wp01S1JdbcQueryTimeoutInvestigationTest` | `t21TransactionRollback` |
| 257 | `com.ashenrealms.rpg.database.Wp01S1JdbcQueryTimeoutInvestigationTest` | `t22SameConnectionAfterRollback` |
| 258 | `com.ashenrealms.rpg.database.Wp01S1JdbcQueryTimeoutInvestigationTest` | `t20CpuBoundSelectCompletesDespiteQueryTimeout` |
| 259 | `com.ashenrealms.rpg.database.Wp01S1JdbcQueryTimeoutInvestigationTest` | `t25WriterLockTimeoutPrecedence` |
| 260 | `com.ashenrealms.rpg.database.Wp01S2DatabaseManagerShutdownTest` | `t27DeferredCloseFailsClosed` |
| 261 | `com.ashenrealms.rpg.database.Wp01S2DatabaseManagerShutdownTest` | `t03LiveWorkerOwnsDeferredClose` |
| 262 | `com.ashenrealms.rpg.database.Wp01S2DatabaseManagerShutdownTest` | `t02DrainTenRejectEleventh` |
| 263 | `com.ashenrealms.rpg.database.Wp01S2DatabaseManagerShutdownTest` | `t33InterruptWaitsForCooperativeWorker` |
| 264 | `com.ashenrealms.rpg.database.Wp01S2DatabaseManagerShutdownTest` | `t07FlushFailureStillCloses` |
| 265 | `com.ashenrealms.rpg.database.Wp01S2DatabaseManagerShutdownTest` | `t26BurstAtSubmissionBoundary` |
| 266 | `com.ashenrealms.rpg.database.Wp01S2DatabaseManagerShutdownTest` | `t01CleanShutdownAndReopen` |
| 267 | `com.ashenrealms.rpg.database.Wp01S2DatabaseManagerShutdownTest` | `t06CoordinatorCloseFailsClosed` |
| 268 | `com.ashenrealms.rpg.database.Wp01S2DatabaseManagerShutdownTest` | `t32SingleFlightAcrossConcurrentAndRepeatedCalls` |
| 269 | `com.ashenrealms.rpg.database.Wp01S2DatabaseManagerShutdownTest` | `t35UnlinkFailureAllowsReopen` |
| 270 | `com.ashenrealms.rpg.database.Wp01S2DatabaseManagerShutdownTest` | `t23WorkerBusyReleasesConnectionLock` |
| 271 | `com.ashenrealms.rpg.database.Wp01S2DatabaseManagerShutdownTest` | `t24ScopedBusyTimeoutDuringFinalPersistence` |
| 272 | `com.ashenrealms.rpg.database.Wp01S2DatabaseManagerShutdownTest` | `t08ConcurrentSubmissionDuringShutdown` |
| 273 | `com.ashenrealms.rpg.database.Wp01S2DatabaseManagerShutdownTest` | `t04InterruptedShutdownRetainsOwnership` |
| 274 | `com.ashenrealms.rpg.hud.HudDomainViewTest` | `wrongEpochPeekNeverAdmitsOrDiscardsPreviousState` |
| 275 | `com.ashenrealms.rpg.hud.HudDomainViewTest` | `legacyObserverDetachesTwiceAndMissingEntrySkipsHealth` |
| 276 | `com.ashenrealms.rpg.hud.HudDomainViewTest` | `directControlsKeepIndependentDeadlinesAfterDiminishingReturns` |
| 277 | `com.ashenrealms.rpg.hud.HudDomainViewTest` | `oneSnapshotSuppliesBothProjectionsAcrossRealMaxChanges` |
| 278 | `com.ashenrealms.rpg.hud.HudDomainViewTest` | `samplingAcrossDeadlinesDoesNotAdvanceExpireNotifyOrRefill` |
| 279 | `com.ashenrealms.rpg.hud.HudDomainViewTest` | `realWindupCommitsOnlyOnAdvanceAndUsesHeldCooldown` |
| 280 | `com.ashenrealms.rpg.hud.HudPresentationTest` | `dirtyBurstIdleTtlAndClockJumpNeverSendCatchupPackets` |
| 281 | `com.ashenrealms.rpg.hud.HudPresentationTest` | `shieldAndWindupReplaceOnlyTheirVisibleFields` |
| 282 | `com.ashenrealms.rpg.hud.HudPresentationTest` | `goldenPriorityAndAsciiFields(int, String)[1]` |
| 283 | `com.ashenrealms.rpg.hud.HudPresentationTest` | `goldenPriorityAndAsciiFields(int, String)[2]` |
| 284 | `com.ashenrealms.rpg.hud.HudPresentationTest` | `goldenPriorityAndAsciiFields(int, String)[3]` |
| 285 | `com.ashenrealms.rpg.hud.HudPresentationTest` | `goldenPriorityAndAsciiFields(int, String)[4]` |
| 286 | `com.ashenrealms.rpg.hud.HudPresentationTest` | `goldenPriorityAndAsciiFields(int, String)[5]` |
| 287 | `com.ashenrealms.rpg.hud.HudPresentationTest` | `goldenPriorityAndAsciiFields(int, String)[6]` |
| 288 | `com.ashenrealms.rpg.hud.HudPresentationTest` | `goldenPriorityAndAsciiFields(int, String)[7]` |
| 289 | `com.ashenrealms.rpg.hud.HudPresentationTest` | `alertPriorityExpiryAndLifeFenceRestoreLatestBackground` |
| 290 | `com.ashenrealms.rpg.hud.VanillaHealthMathTest` | `absorptionCapsAtNineOnTheSameMaximum(double, double)[1]` |
| 291 | `com.ashenrealms.rpg.hud.VanillaHealthMathTest` | `absorptionCapsAtNineOnTheSameMaximum(double, double)[2]` |
| 292 | `com.ashenrealms.rpg.hud.VanillaHealthMathTest` | `absorptionCapsAtNineOnTheSameMaximum(double, double)[3]` |
| 293 | `com.ashenrealms.rpg.hud.VanillaHealthMathTest` | `absorptionCapsAtNineOnTheSameMaximum(double, double)[4]` |
| 294 | `com.ashenrealms.rpg.hud.VanillaHealthMathTest` | `deadUnreadyOrNonFiniteNeverWrites(double, double, double, boolean, boolean)[1]` |
| 295 | `com.ashenrealms.rpg.hud.VanillaHealthMathTest` | `deadUnreadyOrNonFiniteNeverWrites(double, double, double, boolean, boolean)[2]` |
| 296 | `com.ashenrealms.rpg.hud.VanillaHealthMathTest` | `deadUnreadyOrNonFiniteNeverWrites(double, double, double, boolean, boolean)[3]` |
| 297 | `com.ashenrealms.rpg.hud.VanillaHealthMathTest` | `deadUnreadyOrNonFiniteNeverWrites(double, double, double, boolean, boolean)[4]` |
| 298 | `com.ashenrealms.rpg.hud.VanillaHealthMathTest` | `deadUnreadyOrNonFiniteNeverWrites(double, double, double, boolean, boolean)[5]` |
| 299 | `com.ashenrealms.rpg.hud.VanillaHealthMathTest` | `deadUnreadyOrNonFiniteNeverWrites(double, double, double, boolean, boolean)[6]` |
| 300 | `com.ashenrealms.rpg.hud.VanillaHealthMathTest` | `deadUnreadyOrNonFiniteNeverWrites(double, double, double, boolean, boolean)[7]` |
| 301 | `com.ashenrealms.rpg.hud.VanillaHealthMathTest` | `deadUnreadyOrNonFiniteNeverWrites(double, double, double, boolean, boolean)[8]` |
| 302 | `com.ashenrealms.rpg.hud.VanillaHealthMathTest` | `deadUnreadyOrNonFiniteNeverWrites(double, double, double, boolean, boolean)[9]` |
| 303 | `com.ashenrealms.rpg.hud.VanillaHealthMathTest` | `deadUnreadyOrNonFiniteNeverWrites(double, double, double, boolean, boolean)[10]` |
| 304 | `com.ashenrealms.rpg.hud.VanillaHealthMathTest` | `deadUnreadyOrNonFiniteNeverWrites(double, double, double, boolean, boolean)[11]` |
| 305 | `com.ashenrealms.rpg.hud.VanillaHealthMathTest` | `deadUnreadyOrNonFiniteNeverWrites(double, double, double, boolean, boolean)[12]` |
| 306 | `com.ashenrealms.rpg.hud.VanillaHealthMathTest` | `positiveHealthUsesNormalizedLivingFloor(double, double, double)[1]` |
| 307 | `com.ashenrealms.rpg.hud.VanillaHealthMathTest` | `positiveHealthUsesNormalizedLivingFloor(double, double, double)[2]` |
| 308 | `com.ashenrealms.rpg.hud.VanillaHealthMathTest` | `positiveHealthUsesNormalizedLivingFloor(double, double, double)[3]` |
| 309 | `com.ashenrealms.rpg.hud.VanillaHealthMathTest` | `positiveHealthUsesNormalizedLivingFloor(double, double, double)[4]` |
| 310 | `com.ashenrealms.rpg.hud.VanillaHealthMathTest` | `positiveHealthUsesNormalizedLivingFloor(double, double, double)[5]` |
| 311 | `com.ashenrealms.rpg.hud.VanillaHealthMathTest` | `missingSnapshotSkipsProjection` |
| 312 | `com.ashenrealms.rpg.hud.VanillaHealthMathTest` | `negativeShieldSkipsBothWrites` |
| 313 | `com.ashenrealms.rpg.listeners.PaperHudBridgeTest` | `postAdvancePumpReadsOnceAndWorkerCallbacksNeverTouchBukkit` |
| 314 | `com.ashenrealms.rpg.listeners.PaperHudBridgeTest` | `partialRollbackAndShutdownCloseHudBeforeSkillsAndCombat` |
| 315 | `com.ashenrealms.rpg.listeners.PaperHudBridgeTest` | `actionBarPublisherAvoidsComponentAllocationsWhenUnchangedOrThrottled` |
| 316 | `com.ashenrealms.rpg.listeners.PaperHudBridgeTest` | `worldTransitionRestoresOwnedAttributesWithoutRemovingForeignModifiers` |
| 317 | `com.ashenrealms.rpg.listeners.PaperHudBridgeTest` | `vanillaHealthBridgeProjectsTinyHpShieldCapAndMaxHpChanges` |
| 318 | `com.ashenrealms.rpg.listeners.PaperSkillLifecycleTest` | `retireCancelsFlightTrapZoneAndMarkAcrossWorldWithoutChangingCharacterData` |
| 319 | `com.ashenrealms.rpg.listeners.PaperSkillLifecycleTest` | `deathUsesOneClaimPreservesLongCooldownAndShutdownClosesAdmission` |
| 320 | `com.ashenrealms.rpg.listeners.PaperSkillLifecycleTest` | `oneTransientSpeedModifierTracksRacialAimBlinkAndSlowWithoutTouchingForeignModifier` |
| 321 | `com.ashenrealms.rpg.listeners.PaperSkillLifecycleTest` | `staleQueuedWorkNeverMaterializesIntoAnotherLife(String)[1]` |
| 322 | `com.ashenrealms.rpg.listeners.PaperSkillLifecycleTest` | `staleQueuedWorkNeverMaterializesIntoAnotherLife(String)[2]` |
| 323 | `com.ashenrealms.rpg.listeners.PaperSkillLifecycleTest` | `staleQueuedWorkNeverMaterializesIntoAnotherLife(String)[3]` |
| 324 | `com.ashenrealms.rpg.listeners.PaperSkillLifecycleTest` | `staleQueuedWorkNeverMaterializesIntoAnotherLife(String)[4]` |
| 325 | `com.ashenrealms.rpg.listeners.PaperSkillLifecycleTest` | `paperHitboxesUseNearestFaceRayConeAndGroundAnchor` |
| 326 | `com.ashenrealms.rpg.listeners.PaperSkillPipelineTest` | `paperBlinkProbeChecksSweptBodyArenaLosHeightAndRealDodge(boolean, boolean, boolean, double, boolean)[1]` |
| 327 | `com.ashenrealms.rpg.listeners.PaperSkillPipelineTest` | `paperBlinkProbeChecksSweptBodyArenaLosHeightAndRealDodge(boolean, boolean, boolean, double, boolean)[2]` |
| 328 | `com.ashenrealms.rpg.listeners.PaperSkillPipelineTest` | `paperBlinkProbeChecksSweptBodyArenaLosHeightAndRealDodge(boolean, boolean, boolean, double, boolean)[3]` |
| 329 | `com.ashenrealms.rpg.listeners.PaperSkillPipelineTest` | `paperBlinkProbeChecksSweptBodyArenaLosHeightAndRealDodge(boolean, boolean, boolean, double, boolean)[4]` |
| 330 | `com.ashenrealms.rpg.listeners.PaperSkillPipelineTest` | `paperBlinkProbeChecksSweptBodyArenaLosHeightAndRealDodge(boolean, boolean, boolean, double, boolean)[5]` |
| 331 | `com.ashenrealms.rpg.listeners.PaperSkillPipelineTest` | `clickAirBlockEntityAndDamageShareOneIntentPerCasterHandAndTick` |
| 332 | `com.ashenrealms.rpg.listeners.PaperSkillPipelineTest` | `focusSurvivesBasicDodgeAndCancelledWindupThenAppliesOnceToUltimate` |
| 333 | `com.ashenrealms.rpg.listeners.PaperSkillPipelineTest` | `entityAndBlockRightClickShareAdmissionOnBothHands` |
| 334 | `com.ashenrealms.rpg.listeners.PaperSkillPipelineTest` | `arenaDestinationRequiresPositiveEvidenceAndHonorsVeto` |
| 335 | `com.ashenrealms.rpg.listeners.PaperSkillPipelineTest` | `eventRouteDeliversOneParryAndOneStaggerSettlementWithLegacyReturnTypes` |
| 336 | `com.ashenrealms.rpg.listeners.PaperSkillPipelineTest` | `damageEventBreaksRealGrantAndDeliversTheClassReactionOnce(String)[1]` |
| 337 | `com.ashenrealms.rpg.listeners.PaperSkillPipelineTest` | `damageEventBreaksRealGrantAndDeliversTheClassReactionOnce(String)[2]` |
| 338 | `com.ashenrealms.rpg.listeners.PaperSkillPipelineTest` | `supportInputWithNoPartyOnlyReachesSelfAndHostiles(String)[1]` |
| 339 | `com.ashenrealms.rpg.listeners.PaperSkillPipelineTest` | `supportInputWithNoPartyOnlyReachesSelfAndHostiles(String)[2]` |
| 340 | `com.ashenrealms.rpg.listeners.PaperSkillPipelineTest` | `supportInputWithNoPartyOnlyReachesSelfAndHostiles(String)[3]` |
| 341 | `com.ashenrealms.rpg.listeners.PaperSkillPipelineTest` | `supportInputWithNoPartyOnlyReachesSelfAndHostiles(String)[4]` |
| 342 | `com.ashenrealms.rpg.listeners.PaperSkillPipelineTest` | `supportInputWithNoPartyOnlyReachesSelfAndHostiles(String)[5]` |
| 343 | `com.ashenrealms.rpg.listeners.PaperSkillPipelineTest` | `supportInputWithNoPartyOnlyReachesSelfAndHostiles(String)[6]` |
| 344 | `com.ashenrealms.rpg.listeners.PaperSkillPipelineTest` | `paperInputObservesExactMicroGcdBoundary` |
| 345 | `com.ashenrealms.rpg.listeners.PlayerConnectionListenerHardeningTest` | `staleJoinInvalidationPreservesStatsForRapidReconnect` |
| 346 | `com.ashenrealms.rpg.listeners.PlayerConnectionListenerHardeningTest` | `joinSessionCheckRunsOnDatabaseWorker` |
| 347 | `com.ashenrealms.rpg.listeners.SandboxIsolationAndTelemetryTest` | `preflightRejectsProtectedPathAliasAndProbesWorldAndArenaPolicies(Path)` |
| 348 | `com.ashenrealms.rpg.listeners.SandboxIsolationAndTelemetryTest` | `tenFinal10UnitGroupsArePresentOnTestClasspath` |
| 349 | `com.ashenrealms.rpg.listeners.SandboxIsolationAndTelemetryTest` | `simulatedTwoPlayerTelemetryMeetsQ21IdleBurstAndLatencyBudgets` |
| 350 | `com.ashenrealms.rpg.listeners.SkillExtensionCompositionTest` | `legacyAndKitComposeAndDetachWithSingleConsumerAndDeathDelivery` |
| 351 | `com.ashenrealms.rpg.listeners.SkillHotbarAdapterTest` | `insufficientStaminaStillCancelsSwapAndLeavesTheWindupIntact` |
| 352 | `com.ashenrealms.rpg.listeners.SkillHotbarAdapterTest` | `craftingWithProtectedIngredientClearsResult` |
| 353 | `com.ashenrealms.rpg.listeners.SkillHotbarAdapterTest` | `unifiedSwapOwnsOneDodgeAndHonorsUtilityAndExternalCancellation(int, boolean, boolean, boolean, boolean)[1]` |
| 354 | `com.ashenrealms.rpg.listeners.SkillHotbarAdapterTest` | `unifiedSwapOwnsOneDodgeAndHonorsUtilityAndExternalCancellation(int, boolean, boolean, boolean, boolean)[2]` |
| 355 | `com.ashenrealms.rpg.listeners.SkillHotbarAdapterTest` | `unifiedSwapOwnsOneDodgeAndHonorsUtilityAndExternalCancellation(int, boolean, boolean, boolean, boolean)[3]` |
| 356 | `com.ashenrealms.rpg.listeners.SkillHotbarAdapterTest` | `unifiedSwapOwnsOneDodgeAndHonorsUtilityAndExternalCancellation(int, boolean, boolean, boolean, boolean)[4]` |
| 357 | `com.ashenrealms.rpg.listeners.SkillHotbarAdapterTest` | `unifiedSwapOwnsOneDodgeAndHonorsUtilityAndExternalCancellation(int, boolean, boolean, boolean, boolean)[5]` |
| 358 | `com.ashenrealms.rpg.listeners.SkillHotbarAdapterTest` | `unifiedSwapOwnsOneDodgeAndHonorsUtilityAndExternalCancellation(int, boolean, boolean, boolean, boolean)[6]` |
| 359 | `com.ashenrealms.rpg.listeners.SkillHotbarAdapterTest` | `unifiedSwapOwnsOneDodgeAndHonorsUtilityAndExternalCancellation(int, boolean, boolean, boolean, boolean)[7]` |
| 360 | `com.ashenrealms.rpg.listeners.SkillHotbarAdapterTest` | `dragAndArmorStandRespectBothTransferDirections` |
| 361 | `com.ashenrealms.rpg.listeners.SkillHotbarAdapterTest` | `hopperAndDeathDropsPreserveRealItemsAndProtectDisplayTransfers` |
| 362 | `com.ashenrealms.rpg.listeners.SkillHotbarAdapterTest` | `typedPdcRejectsCopiedOwnerWrongSlotMissingWeaponFlagAndOldIssuance` |
| 363 | `com.ashenrealms.rpg.listeners.SkillHotbarAdapterTest` | `protectedWorldDropIsCancelledAndUtilityDropIsAllowed` |
| 364 | `com.ashenrealms.rpg.listeners.SkillHotbarAdapterTest` | `containerCraftBundleAndEquipmentClicksCheckSourceCursorAndDestinations(ClickType)[1]` |
| 365 | `com.ashenrealms.rpg.listeners.SkillHotbarAdapterTest` | `containerCraftBundleAndEquipmentClicksCheckSourceCursorAndDestinations(ClickType)[2]` |
| 366 | `com.ashenrealms.rpg.listeners.SkillHotbarAdapterTest` | `containerCraftBundleAndEquipmentClicksCheckSourceCursorAndDestinations(ClickType)[3]` |
| 367 | `com.ashenrealms.rpg.listeners.SkillHotbarAdapterTest` | `containerCraftBundleAndEquipmentClicksCheckSourceCursorAndDestinations(ClickType)[4]` |
| 368 | `com.ashenrealms.rpg.listeners.SkillHotbarAdapterTest` | `containerCraftBundleAndEquipmentClicksCheckSourceCursorAndDestinations(ClickType)[5]` |
| 369 | `com.ashenrealms.rpg.listeners.SkillHotbarAdapterTest` | `containerCraftBundleAndEquipmentClicksCheckSourceCursorAndDestinations(ClickType)[6]` |
| 370 | `com.ashenrealms.rpg.listeners.SkillHotbarAdapterTest` | `containerCraftBundleAndEquipmentClicksCheckSourceCursorAndDestinations(ClickType)[7]` |
| 371 | `com.ashenrealms.rpg.listeners.SkillHotbarAdapterTest` | `containerCraftBundleAndEquipmentClicksCheckSourceCursorAndDestinations(ClickType)[8]` |
| 372 | `com.ashenrealms.rpg.listeners.SkillHotbarAdapterTest` | `containerCraftBundleAndEquipmentClicksCheckSourceCursorAndDestinations(ClickType)[9]` |
| 373 | `com.ashenrealms.rpg.listeners.SkillHotbarAdapterTest` | `containerCraftBundleAndEquipmentClicksCheckSourceCursorAndDestinations(ClickType)[10]` |
| 374 | `com.ashenrealms.rpg.listeners.SkillHotbarAdapterTest` | `characterStageGrantsTutorialRacialThenFullKitOnly` |
| 375 | `com.ashenrealms.rpg.listeners.SkillHotbarAdapterTest` | `evacuatesWholeStacksInPriorityOrderAndRetriesWithoutLoss(String, boolean)[1]` |
| 376 | `com.ashenrealms.rpg.listeners.SkillHotbarAdapterTest` | `evacuatesWholeStacksInPriorityOrderAndRetriesWithoutLoss(String, boolean)[2]` |
| 377 | `com.ashenrealms.rpg.listeners.SkillHotbarAdapterTest` | `evacuatesWholeStacksInPriorityOrderAndRetriesWithoutLoss(String, boolean)[3]` |
| 378 | `com.ashenrealms.rpg.listeners.SkillHotbarAdapterTest` | `evacuatesWholeStacksInPriorityOrderAndRetriesWithoutLoss(String, boolean)[4]` |
| 379 | `com.ashenrealms.rpg.listeners.VanillaIsolationAndCooldownTest` | `pendingDeathAndZeroHpAliveJoinGateHealthWrites` |
| 380 | `com.ashenrealms.rpg.listeners.VanillaIsolationAndCooldownTest` | `sharedMaterialIconsKeepIndependentCooldownGroupsAndSyncDeadlines` |
| 381 | `com.ashenrealms.rpg.listeners.VanillaIsolationAndCooldownTest` | `vanillaRegainTotemAndGoldenAppleAreCancelledInManagedWorldOnly` |
| 382 | `com.ashenrealms.rpg.listeners.Wp04PaperAdapterTest` | `towerWorldSelectionAndCancelledEventsRespectVanillaOwnership` |
| 383 | `com.ashenrealms.rpg.listeners.Wp04PaperAdapterTest` | `missingFloorCoordinatesAndMissingWorldBothAllowSanctuaryFallback` |
| 384 | `com.ashenrealms.rpg.listeners.Wp04PaperAdapterTest` | `verticalBukkitPitchUsesHorizontalYawForBothInputDirections` |
| 385 | `com.ashenrealms.rpg.skills.CastSettlementTest` | `dodgeChargesItsOwnPoolOnceAndLeavesTheReservedSkillFree` |
| 386 | `com.ashenrealms.rpg.skills.CastSettlementTest` | `admissionAndReentrantShutdownReleaseOnlyTheAcceptedHold` |
| 387 | `com.ashenrealms.rpg.skills.CastSettlementTest` | `elvenFocusSurvivesCancellationAndIsConsumedAtCommit` |
| 388 | `com.ashenrealms.rpg.skills.CastSettlementTest` | `firstTerminalOutcomeOwnsQuoteAndAllReplays(String)[1]` |
| 389 | `com.ashenrealms.rpg.skills.CastSettlementTest` | `firstTerminalOutcomeOwnsQuoteAndAllReplays(String)[2]` |
| 390 | `com.ashenrealms.rpg.skills.CastSettlementTest` | `firstTerminalOutcomeOwnsQuoteAndAllReplays(String)[3]` |
| 391 | `com.ashenrealms.rpg.skills.CastSettlementTest` | `firstTerminalOutcomeOwnsQuoteAndAllReplays(String)[4]` |
| 392 | `com.ashenrealms.rpg.skills.CastSettlementTest` | `firstTerminalOutcomeOwnsQuoteAndAllReplays(String)[5]` |
| 393 | `com.ashenrealms.rpg.skills.CastSettlementTest` | `firstTerminalOutcomeOwnsQuoteAndAllReplays(String)[6]` |
| 394 | `com.ashenrealms.rpg.skills.CastSettlementTest` | `firstTerminalOutcomeOwnsQuoteAndAllReplays(String)[7]` |
| 395 | `com.ashenrealms.rpg.skills.CastSettlementTest` | `delayedTerminalCallbacksCannotSettleTheNextWindup` |
| 396 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `replacementTrapMustArmAgainAndOldLifeCannotDeliverAProjectile` |
| 397 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `defensiveLayersRespectBothSignedCaps` |
| 398 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `expiredBuffDuringWindupDoesNotChangeOffensiveSnapshotAndResourcesCanRejectEveryKit` |
| 399 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `flightChecksCurrentDefenseAndLagSkipsMissedWaves` |
| 400 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `bossTrapConvertsRootAndKeepsSeparateTrappedAndCriticalBonuses` |
| 401 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[1]` |
| 402 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[2]` |
| 403 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[3]` |
| 404 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[4]` |
| 405 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[5]` |
| 406 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[6]` |
| 407 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[7]` |
| 408 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[8]` |
| 409 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[9]` |
| 410 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[10]` |
| 411 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[11]` |
| 412 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[12]` |
| 413 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[13]` |
| 414 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[14]` |
| 415 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[15]` |
| 416 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[16]` |
| 417 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[17]` |
| 418 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[18]` |
| 419 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[19]` |
| 420 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[20]` |
| 421 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[21]` |
| 422 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[22]` |
| 423 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[23]` |
| 424 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[24]` |
| 425 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[25]` |
| 426 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[26]` |
| 427 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[27]` |
| 428 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[28]` |
| 429 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[29]` |
| 430 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[30]` |
| 431 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[31]` |
| 432 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[32]` |
| 433 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[33]` |
| 434 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[34]` |
| 435 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[35]` |
| 436 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[36]` |
| 437 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[37]` |
| 438 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[38]` |
| 439 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[39]` |
| 440 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[40]` |
| 441 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[41]` |
| 442 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[42]` |
| 443 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[43]` |
| 444 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[44]` |
| 445 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[45]` |
| 446 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[46]` |
| 447 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[47]` |
| 448 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[48]` |
| 449 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[49]` |
| 450 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[50]` |
| 451 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[51]` |
| 452 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[52]` |
| 453 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[53]` |
| 454 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[54]` |
| 455 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[55]` |
| 456 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[56]` |
| 457 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[57]` |
| 458 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[58]` |
| 459 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[59]` |
| 460 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[60]` |
| 461 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[61]` |
| 462 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[62]` |
| 463 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[63]` |
| 464 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[64]` |
| 465 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[65]` |
| 466 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[66]` |
| 467 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[67]` |
| 468 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[68]` |
| 469 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[69]` |
| 470 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[70]` |
| 471 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[71]` |
| 472 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[72]` |
| 473 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[73]` |
| 474 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[74]` |
| 475 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[75]` |
| 476 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[76]` |
| 477 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[77]` |
| 478 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[78]` |
| 479 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[79]` |
| 480 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[80]` |
| 481 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[81]` |
| 482 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[82]` |
| 483 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[83]` |
| 484 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[84]` |
| 485 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[85]` |
| 486 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[86]` |
| 487 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[87]` |
| 488 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[88]` |
| 489 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[89]` |
| 490 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[90]` |
| 491 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[91]` |
| 492 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[92]` |
| 493 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[93]` |
| 494 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[94]` |
| 495 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[95]` |
| 496 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[96]` |
| 497 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[97]` |
| 498 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[98]` |
| 499 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[99]` |
| 500 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[100]` |
| 501 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[101]` |
| 502 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[102]` |
| 503 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[103]` |
| 504 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[104]` |
| 505 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[105]` |
| 506 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[106]` |
| 507 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[107]` |
| 508 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[108]` |
| 509 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[109]` |
| 510 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[110]` |
| 511 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[111]` |
| 512 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[112]` |
| 513 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[113]` |
| 514 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[114]` |
| 515 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[115]` |
| 516 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[116]` |
| 517 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[117]` |
| 518 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[118]` |
| 519 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[119]` |
| 520 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[120]` |
| 521 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[121]` |
| 522 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[122]` |
| 523 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[123]` |
| 524 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[124]` |
| 525 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[125]` |
| 526 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[126]` |
| 527 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[127]` |
| 528 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[128]` |
| 529 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[129]` |
| 530 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[130]` |
| 531 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[131]` |
| 532 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[132]` |
| 533 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[133]` |
| 534 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[134]` |
| 535 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[135]` |
| 536 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[136]` |
| 537 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[137]` |
| 538 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[138]` |
| 539 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[139]` |
| 540 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[140]` |
| 541 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[141]` |
| 542 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[142]` |
| 543 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[143]` |
| 544 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `classKitAtThreeLevelsAndTwoRolls(String, int, boolean)[144]` |
| 545 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `volleySharesEachArrowsRollAcrossItsContactsAndTreatsOtherArrowsIndependently` |
| 546 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `orderedCleaveUsesAbsoluteSecondaryAndWardenIcdIsIndependentOfCadence` |
| 547 | `com.ashenrealms.rpg.skills.ClassKitsTest` | `heavyStrikeAddsStunBonusAndWaveCleansTwoOldestOnly` |
| 548 | `com.ashenrealms.rpg.skills.ClassPassivesTest` | `absorbedMeleePulseAndRefundRespectIndependentIcdAndActualAbsorption` |
| 549 | `com.ashenrealms.rpg.skills.ClassPassivesTest` | `shieldRebukeAndArcanePulseUseGrantIdentityAndTerminalReason(Kind)[1]` |
| 550 | `com.ashenrealms.rpg.skills.ClassPassivesTest` | `shieldRebukeAndArcanePulseUseGrantIdentityAndTerminalReason(Kind)[2]` |
| 551 | `com.ashenrealms.rpg.skills.ClassPassivesTest` | `shieldRebukeAndArcanePulseUseGrantIdentityAndTerminalReason(Kind)[3]` |
| 552 | `com.ashenrealms.rpg.skills.ClassPassivesTest` | `shieldRebukeAndArcanePulseUseGrantIdentityAndTerminalReason(Kind)[4]` |
| 553 | `com.ashenrealms.rpg.skills.ClassPassivesTest` | `shieldRebukeAndArcanePulseUseGrantIdentityAndTerminalReason(Kind)[5]` |
| 554 | `com.ashenrealms.rpg.skills.ClassPassivesTest` | `multiTargetDetonationConsumesOneMarkPerInternalWindow` |
| 555 | `com.ashenrealms.rpg.skills.ClassPassivesTest` | `resolveCountsOnlyLandedBasicActualBashInterruptOrSingleParryAndSpendsOnce` |
| 556 | `com.ashenrealms.rpg.skills.ClassPassivesTest` | `deadeyeRollsEachArrowAndShortensOnlyOneRunningCycle` |
| 557 | `com.ashenrealms.rpg.skills.ClassPassivesTest` | `resonanceUsesOwnMarkPreHitBurnAndConsumesChillOnce` |
| 558 | `com.ashenrealms.rpg.skills.ClassPassivesTest` | `graceCapsAtThreeAndExpiresAfterEightSeconds` |
| 559 | `com.ashenrealms.rpg.skills.CombatSeamIntegrationTest` | `actualCriticalHitAndTrueBashInterruptReachClassPassivesOnce` |
| 560 | `com.ashenrealms.rpg.skills.CombatSeamIntegrationTest` | `insufficientRealStaminaPreservesWindupAndLastSuccessfulDodge` |
| 561 | `com.ashenrealms.rpg.skills.CombatSeamIntegrationTest` | `realDodgeRefundsReservedWindupAndOpensBlinkAtEightTenths` |
| 562 | `com.ashenrealms.rpg.skills.CombatSeamIntegrationTest` | `arcanePulseRequiresRealDamageBreak(boolean)[1]` |
| 563 | `com.ashenrealms.rpg.skills.CombatSeamIntegrationTest` | `arcanePulseRequiresRealDamageBreak(boolean)[2]` |
| 564 | `com.ashenrealms.rpg.skills.CombatSeamIntegrationTest` | `oneRealParryRiposteAndResolveStackSurviveObserverReplay` |
| 565 | `com.ashenrealms.rpg.skills.CombatSeamIntegrationTest` | `actualSacredShieldAbsorptionAndTerminalReturnManaOnce(boolean)[1]` |
| 566 | `com.ashenrealms.rpg.skills.CombatSeamIntegrationTest` | `actualSacredShieldAbsorptionAndTerminalReturnManaOnce(boolean)[2]` |
| 567 | `com.ashenrealms.rpg.skills.CombatSeamIntegrationTest` | `shieldLegacyReturnCapFifoAndEveryTerminalIdentityAreStable` |
| 568 | `com.ashenrealms.rpg.skills.CombatSeamIntegrationTest` | `callbackOfRetiredSessionCannotSpendAReconnectedPlayersResources` |
| 569 | `com.ashenrealms.rpg.skills.CombatSeamIntegrationTest` | `legacyHitBreaksOnlyVictimWindupAndSettlesHalfEvenOnReplay` |
| 570 | `com.ashenrealms.rpg.skills.CombatSeamIntegrationTest` | `oneHopBondUsesBothRealResourcePoolsAndDoesNotConsumeGuardianPoise` |
| 571 | `com.ashenrealms.rpg.skills.CombatSeamIntegrationTest` | `legacyReceivesLiveDefenseModifiersAndShieldEventsSeeCommittedHp` |
| 572 | `com.ashenrealms.rpg.skills.DodgeAdmissionTest` | `independentWindowsOpenAtFourAndEightTenths` |
| 573 | `com.ashenrealms.rpg.skills.DodgeAdmissionTest` | `invalidBlinkNeverChargesOrStartsCooldown(boolean, boolean, boolean, double, boolean)[1]` |
| 574 | `com.ashenrealms.rpg.skills.DodgeAdmissionTest` | `invalidBlinkNeverChargesOrStartsCooldown(boolean, boolean, boolean, double, boolean)[2]` |
| 575 | `com.ashenrealms.rpg.skills.DodgeAdmissionTest` | `invalidBlinkNeverChargesOrStartsCooldown(boolean, boolean, boolean, double, boolean)[3]` |
| 576 | `com.ashenrealms.rpg.skills.DodgeAdmissionTest` | `invalidBlinkNeverChargesOrStartsCooldown(boolean, boolean, boolean, double, boolean)[4]` |
| 577 | `com.ashenrealms.rpg.skills.DodgeAdmissionTest` | `invalidBlinkNeverChargesOrStartsCooldown(boolean, boolean, boolean, double, boolean)[5]` |
| 578 | `com.ashenrealms.rpg.skills.DodgeAdmissionTest` | `invalidBlinkNeverChargesOrStartsCooldown(boolean, boolean, boolean, double, boolean)[6]` |
| 579 | `com.ashenrealms.rpg.skills.PvePhaseBridgeTest` | `dotAndWavesCheckCurrentPolicySkipLagAndRejectReplacementGeneration` |
| 580 | `com.ashenrealms.rpg.skills.PvePhaseBridgeTest` | `sameSkillRoutesHpAndPoiseToOnlyTheSelectedPool(TargetKind)[1]` |
| 581 | `com.ashenrealms.rpg.skills.PvePhaseBridgeTest` | `sameSkillRoutesHpAndPoiseToOnlyTheSelectedPool(TargetKind)[2]` |
| 582 | `com.ashenrealms.rpg.skills.PvePhaseBridgeTest` | `sameSkillRoutesHpAndPoiseToOnlyTheSelectedPool(TargetKind)[3]` |
| 583 | `com.ashenrealms.rpg.skills.PvePhaseBridgeTest` | `mobDrBossConversionSlowCapsSaturationAndRecoveryUseActualKind` |
| 584 | `com.ashenrealms.rpg.skills.PvePhaseBridgeTest` | `bossKeepsTrapMarksWhileMobBashInterruptIsIndependentOfStunDr` |
| 585 | `com.ashenrealms.rpg.skills.PvePhaseBridgeTest` | `policyAndDistanceThenUuidOrderingPrecedeCap` |
| 586 | `com.ashenrealms.rpg.skills.PvePhaseBridgeTest` | `pendingProjectileCannotMutateAnInvalidatedTarget(String)[1]` |
| 587 | `com.ashenrealms.rpg.skills.PvePhaseBridgeTest` | `pendingProjectileCannotMutateAnInvalidatedTarget(String)[2]` |
| 588 | `com.ashenrealms.rpg.skills.PvePhaseBridgeTest` | `pendingProjectileCannotMutateAnInvalidatedTarget(String)[3]` |
| 589 | `com.ashenrealms.rpg.skills.PvePhaseBridgeTest` | `pendingProjectileCannotMutateAnInvalidatedTarget(String)[4]` |
| 590 | `com.ashenrealms.rpg.skills.PvePhaseBridgeTest` | `pendingProjectileCannotMutateAnInvalidatedTarget(String)[5]` |
| 591 | `com.ashenrealms.rpg.skills.PvePhaseBridgeTest` | `pendingProjectileCannotMutateAnInvalidatedTarget(String)[6]` |
| 592 | `com.ashenrealms.rpg.skills.PvePhaseBridgeTest` | `pendingProjectileCannotMutateAnInvalidatedTarget(String)[7]` |
| 593 | `com.ashenrealms.rpg.skills.PvePhaseBridgeTest` | `pendingProjectileCannotMutateAnInvalidatedTarget(String)[8]` |
| 594 | `com.ashenrealms.rpg.skills.PvePhaseBridgeTest` | `pendingProjectileCannotMutateAnInvalidatedTarget(String)[9]` |
| 595 | `com.ashenrealms.rpg.skills.PvePhaseBridgeTest` | `pendingProjectileCannotMutateAnInvalidatedTarget(String)[10]` |
| 596 | `com.ashenrealms.rpg.skills.PvePhaseBridgeTest` | `flightRevalidatesContactAtTheExactArrivalTime(String, int)[1]` |
| 597 | `com.ashenrealms.rpg.skills.PvePhaseBridgeTest` | `flightRevalidatesContactAtTheExactArrivalTime(String, int)[2]` |
| 598 | `com.ashenrealms.rpg.skills.PvePhaseBridgeTest` | `claimedImpactOwnsFilteredEvadedAndDuplicateVanillaEvents` |
| 599 | `com.ashenrealms.rpg.skills.PvePhaseBridgeTest` | `aLiveGroundContactLeavingWorldDelegatesUnmanagedEventAndNeverChargesHp` |
| 600 | `com.ashenrealms.rpg.skills.RacialKitsTest` | `physicalAndFrostDefenseUseVictimBuffsAndRaceOnlyOnce` |
| 601 | `com.ashenrealms.rpg.skills.RacialKitsTest` | `eachRacialCastUsesItsOwnDynamicHook(String)[1]` |
| 602 | `com.ashenrealms.rpg.skills.RacialKitsTest` | `eachRacialCastUsesItsOwnDynamicHook(String)[2]` |
| 603 | `com.ashenrealms.rpg.skills.RacialKitsTest` | `eachRacialCastUsesItsOwnDynamicHook(String)[3]` |
| 604 | `com.ashenrealms.rpg.skills.RacialKitsTest` | `eachRacialCastUsesItsOwnDynamicHook(String)[4]` |
| 605 | `com.ashenrealms.rpg.skills.RacialKitsTest` | `eachRacialCastUsesItsOwnDynamicHook(String)[5]` |
| 606 | `com.ashenrealms.rpg.skills.RacialKitsTest` | `eachRacialCastUsesItsOwnDynamicHook(String)[6]` |
| 607 | `com.ashenrealms.rpg.skills.RacialKitsTest` | `eachRacialCastUsesItsOwnDynamicHook(String)[7]` |
| 608 | `com.ashenrealms.rpg.skills.RacialKitsTest` | `strongestSlowCapsAndMovementFloorApplyToOneCombinedRatio` |
| 609 | `com.ashenrealms.rpg.skills.RacialKitsTest` | `veilBreaksOnceOnEachQualifyingAction(String)[1]` |
| 610 | `com.ashenrealms.rpg.skills.RacialKitsTest` | `veilBreaksOnceOnEachQualifyingAction(String)[2]` |
| 611 | `com.ashenrealms.rpg.skills.RacialKitsTest` | `veilBreaksOnceOnEachQualifyingAction(String)[3]` |
| 612 | `com.ashenrealms.rpg.skills.RacialKitsTest` | `veilBreaksOnceOnEachQualifyingAction(String)[4]` |
| 613 | `com.ashenrealms.rpg.skills.RacialKitsTest` | `veilBreaksOnceOnEachQualifyingAction(String)[5]` |
| 614 | `com.ashenrealms.rpg.skills.RacialKitsTest` | `veilBreaksOnceOnEachQualifyingAction(String)[6]` |
| 615 | `com.ashenrealms.rpg.skills.SkillConfigReaderTest` | `costsUseClassOnlyProfileEvenWhenRaceChangesLiveMp` |
| 616 | `com.ashenrealms.rpg.skills.SkillConfigReaderTest` | `rejectsBrokenRosterWithoutMutatingPublishedCatalog` |
| 617 | `com.ashenrealms.rpg.skills.SkillConfigReaderTest` | `catalogMatchesRosterBindingsAndCombatCoefficients` |
| 618 | `com.ashenrealms.rpg.skills.SkillConfigReaderTest` | `phaseOraclesSeparateImpactGroundAndNonCriticalBurn` |
| 619 | `com.ashenrealms.rpg.skills.SkillConfigReaderTest` | `packagedModifiersMatchEveryDec03CellAndRaceBaseline` |
| 620 | `com.ashenrealms.rpg.skills.SkillConfigReaderTest` | `tierFixturesMatchAll93TrackAReferenceRows` |
| 621 | `com.ashenrealms.rpg.skills.SkillConfigReaderTest` | `packagedBasicProfilesMatchSignedRangesAndDisplayPoise` |
| 622 | `com.ashenrealms.rpg.skills.SkillConfigReaderTest` | `rejectsInvalidBindingNumbersAndCapsWithFieldPaths` |
| 623 | `com.ashenrealms.rpg.skills.SkillCoreTest` | `halfEvenExcessThresholdAndZeroCost` |
| 624 | `com.ashenrealms.rpg.skills.SkillCoreTest` | `tierBoundariesCadenceFloorAndExactDeadline` |
| 625 | `com.ashenrealms.rpg.skills.SkillCoreTest` | `focusConsumesOnceOnlyOnSuccessfulClassCommit` |
| 626 | `com.ashenrealms.rpg.skills.SkillCoreTest` | `expiryPrecedesCommitAtBoundaryAndStartsOnlyOneDeadline` |
| 627 | `com.ashenrealms.rpg.skills.SkillCoreTest` | `microAndStandardGcdAndIcdAreIndependentAndExpireExactly` |
| 628 | `com.ashenrealms.rpg.skills.SkillCoreTest` | `deathUsesGrantedNanosecondsAndQuitPreservesDeadlines` |
| 629 | `com.ashenrealms.rpg.skills.SkillCoreTest` | `focusCombinesCdrAndBoundsUltimateAndSkillFloor` |
| 630 | `com.ashenrealms.rpg.skills.SoloKitsTest` | `bondIsOneHopRejectsCyclesAndBreaksAtEitherBoundary(boolean)[1]` |
| 631 | `com.ashenrealms.rpg.skills.SoloKitsTest` | `bondIsOneHopRejectsCyclesAndBreaksAtEitherBoundary(boolean)[2]` |
| 632 | `com.ashenrealms.rpg.skills.SoloKitsTest` | `celestialOrdersTiesAndLocksEachRecipientAcrossCastersForFifteenSeconds` |
| 633 | `com.ashenrealms.rpg.skills.SoloKitsTest` | `soloFallbacksNeverTouchStranger(String)[1]` |
| 634 | `com.ashenrealms.rpg.skills.SoloKitsTest` | `soloFallbacksNeverTouchStranger(String)[2]` |
| 635 | `com.ashenrealms.rpg.skills.SoloKitsTest` | `soloFallbacksNeverTouchStranger(String)[3]` |
| 636 | `com.ashenrealms.rpg.skills.SoloKitsTest` | `soloFallbacksNeverTouchStranger(String)[4]` |
| 637 | `com.ashenrealms.rpg.skills.SoloKitsTest` | `soloFallbacksNeverTouchStranger(String)[5]` |
| 638 | `com.ashenrealms.rpg.skills.SoloKitsTest` | `soloFallbacksNeverTouchStranger(String)[6]` |
| 639 | `com.ashenrealms.rpg.skills.SoloKitsTest` | `partyChangesDuringWindupAndSanctuaryReplacementUseOnlyCurrentRecipients` |
| 640 | `com.ashenrealms.rpg.stats.StatManagerHardeningTest` | `listenersRunOnTheCallingThread` |
| 641 | `com.ashenrealms.rpg.stats.StatManagerHardeningTest` | `snapshotOnlyDoesNotCacheOrNotifyAndMatchesRecalculation` |
| 642 | `com.ashenrealms.rpg.stats.StatManagerHardeningTest` | `listenerRegistrationIsDeduplicatedAndCanBeRemoved` |
| 643 | `com.ashenrealms.rpg.stats.StatManagerHardeningTest` | `runtimeExceptionFromListenerDoesNotPreventLaterListenersButErrorPropagates` |
| 644 | `com.ashenrealms.rpg.stats.StatManagerHardeningTest` | `staleSessionRecalculationCannotReplaceNewerSessionStats` |
| 645 | `com.ashenrealms.rpg.stats.Wp04DamageCalculatorTest` | `rejectsNonFiniteFieldsAndInvalidRolls` |
| 646 | `com.ashenrealms.rpg.stats.Wp04DamageCalculatorTest` | `resolvedPowerElementsAndOutgoingAreApplied` |
| 647 | `com.ashenrealms.rpg.stats.Wp04DamageCalculatorTest` | `incomingCapsCombinedFloorAndBlockedHits` |
| 648 | `com.ashenrealms.rpg.stats.Wp04DamageCalculatorTest` | `strictCritThresholdAndChanceMultiplierClamps` |
| 649 | `com.ashenrealms.rpg.stats.Wp04DamageCalculatorTest` | `damageTypePenetrationAndArmorFloor` |
| 650 | `com.ashenrealms.rpg.stats.Wp04StatConfigReaderTest` | `readerAcceptsCritOnlyAndDefaultsInvalidKeysIndependently` |
| 651 | `com.ashenrealms.rpg.stats.Wp04StatConfigReaderTest` | `legacyConstructorAndMissingKeyUseZeroCritGrowth` |
| 652 | `com.ashenrealms.rpg.stats.Wp04StatConfigReaderTest` | `legacyProgressionAndCombatReadTheirOwnHpKeys` |
| 653 | `com.ashenrealms.rpg.stats.Wp04StatConfigReaderTest` | `packagedCombatDefaultsMatchOwnerSignOff` |
| 654 | `com.ashenrealms.rpg.stats.Wp04StatGrowthTest` | `modelRejectsInvalidRates` |
| 655 | `com.ashenrealms.rpg.stats.Wp04StatGrowthTest` | `growthSeparatesRatingsAndCritAndClampsAtBounds` |
