# Shard 036: Puppet Master Assistant Redesign Central Registration Addendum - 2026-09-03

Source: `Plans/Commands_System.md`

Source lines: L6395-L6640

Source SHA256: `670f8bbc6faeeb1f1e06a2cd0227a16383fa788772ddaed6ef51fe8c7ab9fff7`

---

## Puppet Master Assistant Redesign Central Registration Addendum - 2026-09-03

This addendum records the central command-contract registration for the approved Puppet Master Assistant redesign. `Plans/UI_Command_Catalog.md` carries the catalog rows, labels, preconditions and reverse-consumer surfaces; this document carries the typed contract identity, the sole future handler, and the exact evidence boundary for each command. Every route below is `handler_unavailable`. A typed contract, a catalog row, and a production-intent wiring row together prove design closure and prove nothing about a native dispatcher, handler execution, rendered control, receipt, storage write, or runtime readiness.

`cmd.chat.goal.start`, `cmd.chat.goal.update` and `cmd.bsd.set` were already centrally registered. This wave revises their request and result contract identities in place. They keep one registration, one handler target, and one wiring identity; no compatibility spelling and no peer row is minted for them.

### Central command contract records

| Command ID | Canonical owner | Sole future handler | Exact request -> result | Current evidence boundary |
|---|---|---|---|---|
| `cmd.chat.goal.start` | `Plans/Goal_Runtime_System.md` | `handlers::goal_runtime::goal_start` | `Plans/goal_runtime_contracts.schema.json#/$defs/GoalStartRequestV2` -> `Plans/goal_runtime_contracts.schema.json#/$defs/GoalStartResultV2` | `handler_unavailable`; owner typed result, receipt and projection only; expected_event_types resolved by the owner event table below |
| `cmd.chat.goal.update` | `Plans/Goal_Runtime_System.md` | `handlers::goal_runtime::goal_update` | `Plans/goal_runtime_contracts.schema.json#/$defs/GoalUpdateRequestV2` -> `Plans/goal_runtime_contracts.schema.json#/$defs/GoalUpdateResultV2` | `handler_unavailable`; owner typed result, receipt and projection only; expected_event_types resolved by the owner event table below |
| `cmd.chat.goal.propose_update` | `Plans/Goal_Runtime_System.md` | `handlers::goal_runtime::goal_propose_update` | `Plans/goal_runtime_contracts.schema.json#/$defs/GoalUpdateProposalRequest` -> `Plans/goal_runtime_contracts.schema.json#/$defs/ApprovalRequest` | `handler_unavailable`; owner typed result, receipt and projection only; expected_event_types resolved by the owner event table below |
| `cmd.chat.goal.pause` | `Plans/Goal_Runtime_System.md` | `handlers::goal_runtime::goal_pause` | `Plans/goal_runtime_contracts.schema.json#/$defs/GoalControlRequestV2` -> `Plans/goal_runtime_contracts.schema.json#/$defs/GoalControlResultV2` | `handler_unavailable`; owner typed result, receipt and projection only; expected_event_types resolved by the owner event table below |
| `cmd.chat.goal.resume` | `Plans/Goal_Runtime_System.md` | `handlers::goal_runtime::goal_resume` | `Plans/goal_runtime_contracts.schema.json#/$defs/GoalControlRequestV2` -> `Plans/goal_runtime_contracts.schema.json#/$defs/GoalControlResultV2` | `handler_unavailable`; owner typed result, receipt and projection only; expected_event_types resolved by the owner event table below |
| `cmd.chat.goal.cancel` | `Plans/Goal_Runtime_System.md` | `handlers::goal_runtime::goal_cancel` | `Plans/goal_runtime_contracts.schema.json#/$defs/GoalControlRequestV2` -> `Plans/goal_runtime_contracts.schema.json#/$defs/GoalControlResultV2` | `handler_unavailable`; owner typed result, receipt and projection only; expected_event_types resolved by the owner event table below |
| `cmd.chat.goal.open_editor` | `Plans/assistant-chat-design.md` | `handlers::assistant_chat::goal_open_editor` | `Plans/assistant_chat_contracts.schema.json#/$defs/GoalEditorRoute` -> `Plans/assistant_chat_contracts.schema.json#/$defs/RouteResult` | `handler_unavailable`; owner typed result, receipt and projection only; `expected_event_types=[]` |
| `cmd.chat.plan.strategy.set` | `Plans/Assistant_Plan_Runtime.md` | `handlers::assistant_plan::plan_strategy_set` | `Plans/assistant_plan_runtime_contracts.schema.json#/$defs/AssistantPlanStrategyRequest` -> `Plans/assistant_plan_runtime_contracts.schema.json#/$defs/AssistantPlanStrategyResult` | `handler_unavailable`; owner typed result, receipt and projection only; expected_event_types resolved by the owner event table below |
| `cmd.chat.plan.create` | `Plans/Assistant_Plan_Runtime.md` | `handlers::assistant_plan::plan_create` | `Plans/assistant_plan_runtime_contracts.schema.json#/$defs/AssistantPlanCreateRequest` -> `Plans/assistant_plan_runtime_contracts.schema.json#/$defs/AssistantPlanCreateResult` | `handler_unavailable`; owner typed result, receipt and projection only; expected_event_types resolved by the owner event table below |
| `cmd.chat.plan.request_revision` | `Plans/Assistant_Plan_Runtime.md` | `handlers::assistant_plan::plan_request_revision` | `Plans/assistant_plan_runtime_contracts.schema.json#/$defs/AssistantPlanRevisionRequest` -> `Plans/assistant_plan_runtime_contracts.schema.json#/$defs/AssistantPlanRevisionResult` | `handler_unavailable`; owner typed result, receipt and projection only; expected_event_types resolved by the owner event table below |
| `cmd.chat.plan.view.set` | `Plans/Assistant_Plan_Runtime.md` | `handlers::assistant_plan::plan_view_set` | `Plans/assistant_plan_runtime_contracts.schema.json#/$defs/AssistantPlanViewRequest` -> `Plans/assistant_plan_runtime_contracts.schema.json#/$defs/AssistantPlanViewResult` | `handler_unavailable`; owner typed result, receipt and projection only; `expected_event_types=[]` |
| `cmd.chat.plan.build` | `Plans/Assistant_Plan_Runtime.md` | `handlers::assistant_plan::plan_build` | `Plans/assistant_plan_runtime_contracts.schema.json#/$defs/AssistantPlanBuildRequest` -> `Plans/assistant_plan_runtime_contracts.schema.json#/$defs/AssistantPlanBuildResult` | `handler_unavailable`; owner typed result, receipt and projection only; expected_event_types resolved by the owner event table below |
| `cmd.chat.plan.build_with_crew` | `Plans/Assistant_Plan_Runtime.md` | `handlers::assistant_plan::plan_build_with_crew` | `Plans/assistant_plan_runtime_contracts.schema.json#/$defs/AssistantPlanCrewBuildRequest` -> `Plans/assistant_plan_runtime_contracts.schema.json#/$defs/AssistantPlanBuildResult` | `handler_unavailable`; owner typed result, receipt and projection only; expected_event_types resolved by the owner event table below |
| `cmd.chat.plan.schedule_build` | `Plans/Scheduling_and_Quota_Resume.md` | `handlers::scheduling::plan_schedule_build` | `Plans/scheduling_and_quota_resume_contracts.schema.json#/$defs/AssistantPlanScheduleRequest` -> `Plans/scheduling_and_quota_resume_contracts.schema.json#/$defs/ExecutionScheduleResult` | `handler_unavailable`; owner typed result, receipt and projection only; expected_event_types resolved by the owner event table below |
| `cmd.chat.plan.cancel` | `Plans/Assistant_Plan_Runtime.md` | `handlers::assistant_plan::plan_cancel` | `Plans/assistant_plan_runtime_contracts.schema.json#/$defs/AssistantPlanCancelRequest` -> `Plans/assistant_plan_runtime_contracts.schema.json#/$defs/AssistantPlanCancelResult` | `handler_unavailable`; owner typed result, receipt and projection only; expected_event_types resolved by the owner event table below |
| `cmd.chat.plan.export` | `Plans/Assistant_Plan_Runtime.md` | `handlers::assistant_plan::plan_export` | `Plans/assistant_plan_runtime_contracts.schema.json#/$defs/AssistantPlanExportRequest` -> `Plans/assistant_plan_runtime_contracts.schema.json#/$defs/ArtifactExportResult` | `handler_unavailable`; owner typed result, receipt and projection only; expected_event_types resolved by the owner event table below |
| `cmd.chat.plan.send_to_planning_wizard` | `Plans/Planning_Wizard.md` | `handlers::planning_wizard::assistant_plan_intake` | `Plans/planning_wizard_contracts.schema.json#/$defs/AssistantPlanHandoffRequest` -> `Plans/planning_wizard_contracts.schema.json#/$defs/PlanningWizardIntakeResult` | `handler_unavailable`; owner typed result, receipt and projection only; expected_event_types resolved by the owner event table below |
| `cmd.chat.plan.open_details` | `Plans/Assistant_Plan_Runtime.md` | `handlers::assistant_plan::plan_open_details` | `Plans/assistant_plan_runtime_contracts.schema.json#/$defs/AssistantPlanRoute` -> `Plans/assistant_plan_runtime_contracts.schema.json#/$defs/RouteResult` | `handler_unavailable`; owner typed result, receipt and projection only; `expected_event_types=[]` |
| `cmd.chat.plan.open_version` | `Plans/Assistant_Plan_Runtime.md` | `handlers::assistant_plan::plan_open_version` | `Plans/assistant_plan_runtime_contracts.schema.json#/$defs/AssistantPlanVersionRoute` -> `Plans/assistant_plan_runtime_contracts.schema.json#/$defs/RouteResult` | `handler_unavailable`; owner typed result, receipt and projection only; one `workspace.layout_changed` when its route adds a tab and none for a reveal (DL-188; amended 2026-10-17, review r1, it read: `expected_event_types=[]`) |
| `cmd.chat.todos.open` | `Plans/ToDo_Runtime.md` | `handlers::todo_runtime::todos_open` | `Plans/todo_runtime_contracts.schema.json#/$defs/TodoRoute` -> `Plans/todo_runtime_contracts.schema.json#/$defs/RouteResult` | `handler_unavailable`; owner typed result, receipt and projection only; `expected_event_types=[]` |
| `cmd.chat.todos.toggle_parent` | `Plans/ToDo_Runtime.md` | `handlers::todo_runtime::todos_toggle_parent` | `Plans/todo_runtime_contracts.schema.json#/$defs/TodoViewRequest` -> `Plans/todo_runtime_contracts.schema.json#/$defs/TodoViewResult` | `handler_unavailable`; owner typed result, receipt and projection only; `expected_event_types=[]` |
| `cmd.chat.todos.open_work` | `Plans/ToDo_Runtime.md` | `handlers::todo_runtime::todos_open_work` | `Plans/todo_runtime_contracts.schema.json#/$defs/TodoWorkRoute` -> `Plans/todo_runtime_contracts.schema.json#/$defs/RouteResult` | `handler_unavailable`; owner typed result, receipt and projection only; `expected_event_types=[]` |
| `cmd.collaboration.configure` | `Plans/Collaborative_Workflows.md` | `handlers::collaboration::configure` | `Plans/collaborative_workflows_contracts.schema.json#/$defs/CollaborationConfigureRequest` -> `Plans/collaborative_workflows_contracts.schema.json#/$defs/CollaborationConfigureResult` | `handler_unavailable`; owner typed result, receipt and projection only; `expected_event_types=[]` |
| `cmd.collaboration.start` | `Plans/Collaborative_Workflows.md` | `handlers::collaboration::start` | `Plans/collaborative_workflows_contracts.schema.json#/$defs/CollaborationStartRequest` -> `Plans/collaborative_workflows_contracts.schema.json#/$defs/CollaborationStartResult` | `handler_unavailable`; owner typed result, receipt and projection only; expected_event_types resolved by the owner event table below |
| `cmd.collaboration.pause` | `Plans/Collaborative_Workflows.md` | `handlers::collaboration::pause` | `Plans/collaborative_workflows_contracts.schema.json#/$defs/CollaborationPauseRequest` -> `Plans/collaborative_workflows_contracts.schema.json#/$defs/CollaborationPauseResult` | `handler_unavailable`; owner typed result, receipt and projection only; expected_event_types resolved by the owner event table below |
| `cmd.collaboration.resume` | `Plans/Collaborative_Workflows.md` | `handlers::collaboration::resume` | `Plans/collaborative_workflows_contracts.schema.json#/$defs/CollaborationResumeRequest` -> `Plans/collaborative_workflows_contracts.schema.json#/$defs/CollaborationResumeResult` | `handler_unavailable`; owner typed result, receipt and projection only; expected_event_types resolved by the owner event table below |
| `cmd.collaboration.cancel` | `Plans/Collaborative_Workflows.md` | `handlers::collaboration::cancel` | `Plans/collaborative_workflows_contracts.schema.json#/$defs/CollaborationCancelRequest` -> `Plans/collaborative_workflows_contracts.schema.json#/$defs/CollaborationCancelResult` | `handler_unavailable`; owner typed result, receipt and projection only; expected_event_types resolved by the owner event table below |
| `cmd.collaboration.message` | `Plans/Collaborative_Workflows.md` | `handlers::collaboration::message` | `Plans/collaborative_workflows_contracts.schema.json#/$defs/CollaborationMessageRequest` -> `Plans/collaborative_workflows_contracts.schema.json#/$defs/CollaborationMessageResult` | `handler_unavailable`; owner typed result, receipt and projection only; expected_event_types resolved by the owner event table below |
| `cmd.collaboration.open` | `Plans/Collaborative_Workflows.md` | `handlers::collaboration::open` | `Plans/collaborative_workflows_contracts.schema.json#/$defs/CollaborationOpenRequest` -> `Plans/collaborative_workflows_contracts.schema.json#/$defs/CollaborationOpenResult` | `handler_unavailable`; owner typed result, receipt and projection only; `expected_event_types=[]` |
| `cmd.collaboration.participant.open` | `Plans/Collaborative_Workflows.md` | `handlers::collaboration::participant_open` | `Plans/collaborative_workflows_contracts.schema.json#/$defs/CollaborationParticipantOpenRequest` -> `Plans/collaborative_workflows_contracts.schema.json#/$defs/CollaborationParticipantOpenResult` | `handler_unavailable`; owner typed result, receipt and projection only; `expected_event_types=[]` |
| `cmd.collaboration.export` | `Plans/Collaborative_Workflows.md` | `handlers::collaboration::export` | `Plans/collaborative_workflows_contracts.schema.json#/$defs/CollaborationExportRequest` -> `Plans/collaborative_workflows_contracts.schema.json#/$defs/CollaborationExportResult` | `handler_unavailable`; owner typed result, receipt and projection only; expected_event_types resolved by the owner event table below |
| `cmd.collaboration.reconfigure` | `Plans/Collaborative_Workflows.md` | `handlers::collaboration::reconfigure` | `Plans/collaborative_workflows_contracts.schema.json#/$defs/CollaborationReconfigureRequest` -> `Plans/collaborative_workflows_contracts.schema.json#/$defs/CollaborationReconfigureResult` | `handler_unavailable`; owner typed result, receipt and projection only; expected_event_types resolved by the owner event table below |
| `cmd.brainstorm.next_round` | `Plans/Collaborative_Workflows.md` | `handlers::collaboration::brainstorm_next_round` | `Plans/collaborative_workflows_contracts.schema.json#/$defs/BrainstormRoundRequest` -> `Plans/collaborative_workflows_contracts.schema.json#/$defs/BrainstormRoundResult` | `handler_unavailable`; owner typed result, receipt and projection only; expected_event_types resolved by the owner event table below |
| `cmd.brainstorm.synthesize_plan` | `Plans/Collaborative_Workflows.md` | `handlers::collaboration::brainstorm_synthesize_plan` | `Plans/collaborative_workflows_contracts.schema.json#/$defs/BrainstormSynthesisRequest` -> `Plans/collaborative_workflows_contracts.schema.json#/$defs/AssistantPlanCreateResult` | `handler_unavailable`; owner typed result, receipt and projection only; expected_event_types resolved by the owner event table below |
| `cmd.review.create_todos` | `Plans/Collaborative_Workflows.md` | `handlers::collaboration::review_create_todos` | `Plans/collaborative_workflows_contracts.schema.json#/$defs/ReviewCreateTodosRequest` -> `Plans/collaborative_workflows_contracts.schema.json#/$defs/ReviewCreateTodosResult` | `handler_unavailable`; owner typed result, receipt and projection only; expected_event_types resolved by the owner event table below |
| `cmd.review.send_findings_to_agent` | `Plans/Collaborative_Workflows.md` | `handlers::collaboration::review_send_findings_to_agent` | `Plans/collaborative_workflows_contracts.schema.json#/$defs/ReviewSendFindingsRequest` -> `Plans/collaborative_workflows_contracts.schema.json#/$defs/CollaborationMessageResult` | `handler_unavailable`; owner typed result, receipt and projection only; expected_event_types resolved by the owner event table below |
| `cmd.review.run_again` | `Plans/Collaborative_Workflows.md` | `handlers::collaboration::review_run_again` | `Plans/collaborative_workflows_contracts.schema.json#/$defs/ReviewRunAgainRequest` -> `Plans/collaborative_workflows_contracts.schema.json#/$defs/CollaborationStartResult` | `handler_unavailable`; owner typed result, receipt and projection only; expected_event_types resolved by the owner event table below |
| `cmd.chat_room.next_round` | `Plans/Collaborative_Workflows.md` | `handlers::collaboration::chat_room_next_round` | `Plans/collaborative_workflows_contracts.schema.json#/$defs/ChatRoomRoundRequest` -> `Plans/collaborative_workflows_contracts.schema.json#/$defs/ChatRoomRoundResult` | `handler_unavailable`; DL-231 / CWR-044: user-only start of exactly one next round at a waiting between-round boundary with pause_between_rounds true and another round available; otherwise run_state_invalid. Preserve the turn policy and return its deterministic participant order. Round 1 starts as part of Start/Grill Me Confirm with no extra round-start command; automatic later round starts mint and dispatch no command; expected_event_types resolved by the owner event table below |
| `cmd.chat_room.summarize` | `Plans/Collaborative_Workflows.md` | `handlers::collaboration::chat_room_summarize` | `Plans/collaborative_workflows_contracts.schema.json#/$defs/ChatRoomSummarizeRequest` -> `Plans/collaborative_workflows_contracts.schema.json#/$defs/ArtifactResult` | `handler_unavailable`; owner typed result, receipt and projection only; expected_event_types resolved by the owner event table below |
| `cmd.chat_room.promote_to_plan` | `Plans/Collaborative_Workflows.md` | `handlers::collaboration::chat_room_promote_to_plan` | `Plans/collaborative_workflows_contracts.schema.json#/$defs/ChatRoomPromotePlanRequest` -> `Plans/collaborative_workflows_contracts.schema.json#/$defs/ChatRoomPromotePlanResult` | `handler_unavailable`; owner typed result, receipt and projection only; expected_event_types resolved by the owner event table below |
| `cmd.chat_room.promote_to_todo` | `Plans/Collaborative_Workflows.md` | `handlers::collaboration::chat_room_promote_to_todo` | `Plans/collaborative_workflows_contracts.schema.json#/$defs/ChatRoomPromoteTodoRequest` -> `Plans/collaborative_workflows_contracts.schema.json#/$defs/ChatRoomPromoteTodoResult` | `handler_unavailable`; owner typed result, receipt and projection only; expected_event_types resolved by the owner event table below |
| `cmd.chat_room.promote_to_goal` | `Plans/Collaborative_Workflows.md` | `handlers::collaboration::chat_room_promote_to_goal` | `Plans/collaborative_workflows_contracts.schema.json#/$defs/ChatRoomPromoteGoalRequest` -> `Plans/collaborative_workflows_contracts.schema.json#/$defs/ChatRoomPromoteGoalResult` | `handler_unavailable`; owner typed result, receipt and projection only; expected_event_types resolved by the owner event table below |
| `cmd.chat.crew_auto.set` | `Plans/Collaborative_Workflows.md` | `handlers::collaboration::crew_auto_set` | `Plans/collaborative_workflows_contracts.schema.json#/$defs/CrewAutoSetRequest` -> `Plans/collaborative_workflows_contracts.schema.json#/$defs/CrewAutoSetResult` | `handler_unavailable`; owner typed result, receipt and projection only; expected_event_types resolved by the owner event table below |
| `cmd.chat.crew_auto.open_config` | `Plans/Collaborative_Workflows.md` | `handlers::collaboration::crew_auto_open_config` | `Plans/collaborative_workflows_contracts.schema.json#/$defs/CrewAutoConfigRoute` -> `Plans/collaborative_workflows_contracts.schema.json#/$defs/RouteResult` | `handler_unavailable`; owner typed result, receipt and projection only; `expected_event_types=[]` |
| `cmd.bsd.set` | `Plans/Back_Seat_Driver.md` | `handlers::back_seat_driver::set_mode` | `Plans/back_seat_driver_contracts.schema.json#/$defs/BackSeatDriverModeSetRequest` -> `Plans/back_seat_driver_contracts.schema.json#/$defs/BackSeatDriverModeSetResult` | `handler_unavailable`; owner typed result, receipt and projection only; expected_event_types resolved by the owner event table below |
| `cmd.bsd.configure` | `Plans/Back_Seat_Driver.md` | `handlers::bsd::configure` | `Plans/back_seat_driver_contracts.schema.json#/$defs/BSDPolicyUpdateRequest` -> `Plans/back_seat_driver_contracts.schema.json#/$defs/BSDPolicyUpdateResult` | `handler_unavailable`; owner typed result, receipt and projection only; expected_event_types resolved by the owner event table below |
| `cmd.bsd.workflow.configure` | `Plans/Back_Seat_Driver.md` | `handlers::bsd::workflow_configure` | `Plans/back_seat_driver_contracts.schema.json#/$defs/BSDWorkflowBindingRequest` -> `Plans/back_seat_driver_contracts.schema.json#/$defs/BSDWorkflowBindingResult` | `handler_unavailable`; owner typed result, receipt and projection only; expected_event_types resolved by the owner event table below |
| `cmd.bsd.assignment.pause` | `Plans/Back_Seat_Driver.md` | `handlers::bsd::assignment_pause` | `Plans/back_seat_driver_contracts.schema.json#/$defs/BSDAssignmentControlRequest` -> `Plans/back_seat_driver_contracts.schema.json#/$defs/BSDAssignmentControlResult` | `handler_unavailable`; owner typed result, receipt and projection only; expected_event_types resolved by the owner event table below |
| `cmd.bsd.assignment.resume` | `Plans/Back_Seat_Driver.md` | `handlers::bsd::assignment_resume` | `Plans/back_seat_driver_contracts.schema.json#/$defs/BSDAssignmentControlRequest` -> `Plans/back_seat_driver_contracts.schema.json#/$defs/BSDAssignmentControlResult` | `handler_unavailable`; owner typed result, receipt and projection only; expected_event_types resolved by the owner event table below |
| `cmd.bsd.assignment.retry` | `Plans/Back_Seat_Driver.md` | `handlers::bsd::assignment_retry` | `Plans/back_seat_driver_contracts.schema.json#/$defs/BSDAssignmentRetryRequest` -> `Plans/back_seat_driver_contracts.schema.json#/$defs/BSDAssignmentRetryResult` | `handler_unavailable`; owner typed result, receipt and projection only; expected_event_types resolved by the owner event table below |
| `cmd.bsd.assignment.stop` | `Plans/Back_Seat_Driver.md` | `handlers::bsd::assignment_stop` | `Plans/back_seat_driver_contracts.schema.json#/$defs/BSDAssignmentControlRequest` -> `Plans/back_seat_driver_contracts.schema.json#/$defs/BSDAssignmentControlResult` | `handler_unavailable`; owner typed result, receipt and projection only; expected_event_types resolved by the owner event table below |
| `cmd.bsd.finding.open` | `Plans/Back_Seat_Driver.md` | `handlers::bsd::finding_open` | `Plans/back_seat_driver_contracts.schema.json#/$defs/BSDFindingRoute` -> `Plans/back_seat_driver_contracts.schema.json#/$defs/RouteResult` | `handler_unavailable`; owner typed result, receipt and projection only; `expected_event_types=[]` |
| `cmd.bsd.open_usage` | `Plans/Back_Seat_Driver.md` | `handlers::bsd::open_usage` | `Plans/back_seat_driver_contracts.schema.json#/$defs/BSDUsageRoute` -> `Plans/back_seat_driver_contracts.schema.json#/$defs/RouteResult` | `handler_unavailable`; owner typed result, receipt and projection only; `expected_event_types=[]` |
| `cmd.bsd.open_transcript` | `Plans/Back_Seat_Driver.md` | `handlers::bsd::open_transcript` | `Plans/back_seat_driver_contracts.schema.json#/$defs/BSDTranscriptRoute` -> `Plans/back_seat_driver_contracts.schema.json#/$defs/RouteResult` | `handler_unavailable`; owner typed result, receipt and projection only; `expected_event_types=[]` |
| `cmd.chat.attachment.add` | `Plans/FileManager.md` | `handlers::chat_attachments::attachment_add` | `Plans/assistant_attachment_contracts.schema.json#/$defs/AttachmentAddRequest` -> `Plans/assistant_attachment_contracts.schema.json#/$defs/AttachmentAddResult` | `handler_unavailable`; owner typed result, receipt and projection only; expected_event_types resolved by the owner event table below |
| `cmd.chat.attachment.remove` | `Plans/FileManager.md` | `handlers::chat_attachments::attachment_remove` | `Plans/assistant_attachment_contracts.schema.json#/$defs/AttachmentRemoveRequest` -> `Plans/assistant_attachment_contracts.schema.json#/$defs/AttachmentRemoveResult` | `handler_unavailable`; owner typed result, receipt and projection only; expected_event_types resolved by the owner event table below |
| `cmd.chat.attachment.retry` | `Plans/FileManager.md` | `handlers::chat_attachments::attachment_retry` | `Plans/assistant_attachment_contracts.schema.json#/$defs/AttachmentRetryRequest` -> `Plans/assistant_attachment_contracts.schema.json#/$defs/AttachmentRetryResult` | `handler_unavailable`; owner typed result, receipt and projection only; expected_event_types resolved by the owner event table below |
| `cmd.chat.attachment.open` | `Plans/FileManager.md` | `handlers::chat_attachments::attachment_open` | `Plans/assistant_attachment_contracts.schema.json#/$defs/AttachmentOpenRequest` -> `Plans/assistant_attachment_contracts.schema.json#/$defs/AttachmentOpenResult` | `handler_unavailable`; owner typed result, receipt and projection only; `expected_event_types=[]` |
| `cmd.chat.attachment.download` | `Plans/FileManager.md` | `handlers::chat_attachments::attachment_download` | `Plans/assistant_attachment_contracts.schema.json#/$defs/AttachmentDownloadRequest` -> `Plans/assistant_attachment_contracts.schema.json#/$defs/AttachmentDownloadResult` | `handler_unavailable`; owner typed result, receipt and projection only; `expected_event_types=[]` |
| `cmd.chat.attachment.details` | `Plans/FileManager.md` | `handlers::chat_attachments::attachment_details` | `Plans/assistant_attachment_contracts.schema.json#/$defs/AttachmentDetailsRequest` -> `Plans/assistant_attachment_contracts.schema.json#/$defs/AttachmentDetailsResult` | `handler_unavailable`; owner typed result, receipt and projection only; `expected_event_types=[]` |
| `cmd.chat.attachment.freeze_reference` | `Plans/FileManager.md` | `handlers::chat_attachments::attachment_freeze_reference` | `Plans/assistant_attachment_contracts.schema.json#/$defs/AttachmentFreeze_ReferenceRequest` -> `Plans/assistant_attachment_contracts.schema.json#/$defs/AttachmentFreeze_ReferenceResult` | `handler_unavailable`; owner typed result, receipt and projection only; expected_event_types resolved by the owner event table below |
| `cmd.chat.attachment.save_to_project` | `Plans/FileManager.md` | `handlers::chat_attachments::attachment_save_to_project` | `Plans/assistant_attachment_contracts.schema.json#/$defs/AttachmentSave_To_ProjectRequest` -> `Plans/assistant_attachment_contracts.schema.json#/$defs/AttachmentSave_To_ProjectResult` | `handler_unavailable`; owner typed result, receipt and projection only; expected_event_types resolved by the owner event table below |
| `cmd.chat.composer.destination.set` | `Plans/assistant-chat-design.md` | `handlers::assistant_chat::composer_destination_set` | `Plans/assistant_chat_contracts.schema.json#/$defs/ComposerDestinationSetRequest` -> `Plans/assistant_chat_contracts.schema.json#/$defs/ComposerDestinationSetResult` | `handler_unavailable`; owner typed result, receipt and projection only; expected_event_types resolved by the owner event table below |
| `cmd.chat.composer.destination.clear` | `Plans/assistant-chat-design.md` | `handlers::assistant_chat::composer_destination_clear` | `Plans/assistant_chat_contracts.schema.json#/$defs/ComposerDestinationClearRequest` -> `Plans/assistant_chat_contracts.schema.json#/$defs/ComposerDestinationClearResult` | `handler_unavailable`; owner typed result, receipt and projection only; expected_event_types resolved by the owner event table below |
| `cmd.chat.schedule_message` | `Plans/Scheduling_and_Quota_Resume.md` | `handlers::scheduling::schedule_message` | `Plans/scheduling_and_quota_resume_contracts.schema.json#/$defs/ScheduledMessageCreateRequest` -> `Plans/scheduling_and_quota_resume_contracts.schema.json#/$defs/ScheduledMessageCreateResult` | `handler_unavailable`; owner typed result, receipt and projection only; expected_event_types resolved by the owner event table below |
| `cmd.chat.schedule_message.update` | `Plans/Scheduling_and_Quota_Resume.md` | `handlers::scheduling::schedule_message_update` | `Plans/scheduling_and_quota_resume_contracts.schema.json#/$defs/ScheduledMessageUpdateRequest` -> `Plans/scheduling_and_quota_resume_contracts.schema.json#/$defs/ScheduledMessageUpdateResult` | `handler_unavailable`; owner typed result, receipt and projection only; expected_event_types resolved by the owner event table below |
| `cmd.chat.schedule_message.cancel` | `Plans/Scheduling_and_Quota_Resume.md` | `handlers::scheduling::schedule_message_cancel` | `Plans/scheduling_and_quota_resume_contracts.schema.json#/$defs/ScheduledMessageCancelRequest` -> `Plans/scheduling_and_quota_resume_contracts.schema.json#/$defs/ScheduledMessageCancelResult` | `handler_unavailable`; owner typed result, receipt and projection only; expected_event_types resolved by the owner event table below |
| `cmd.execution_window.create` | `Plans/Scheduling_and_Quota_Resume.md` | `handlers::scheduling::execution_window_create` | `Plans/scheduling_and_quota_resume_contracts.schema.json#/$defs/ExecutionWindowCreateRequest` -> `Plans/scheduling_and_quota_resume_contracts.schema.json#/$defs/ExecutionWindowCreateResult` | `handler_unavailable`; owner typed result, receipt and projection only; expected_event_types resolved by the owner event table below |
| `cmd.execution_window.update` | `Plans/Scheduling_and_Quota_Resume.md` | `handlers::scheduling::execution_window_update` | `Plans/scheduling_and_quota_resume_contracts.schema.json#/$defs/ExecutionWindowUpdateRequest` -> `Plans/scheduling_and_quota_resume_contracts.schema.json#/$defs/ExecutionWindowUpdateResult` | `handler_unavailable`; owner typed result, receipt and projection only; expected_event_types resolved by the owner event table below |
| `cmd.execution_window.cancel` | `Plans/Scheduling_and_Quota_Resume.md` | `handlers::scheduling::execution_window_cancel` | `Plans/scheduling_and_quota_resume_contracts.schema.json#/$defs/ExecutionWindowCancelRequest` -> `Plans/scheduling_and_quota_resume_contracts.schema.json#/$defs/ExecutionWindowCancelResult` | `handler_unavailable`; owner typed result, receipt and projection only; expected_event_types resolved by the owner event table below |
| `cmd.runtime.quota_resume.set` | `Plans/Scheduling_and_Quota_Resume.md` | `handlers::scheduling::quota_resume_set` | `Plans/scheduling_and_quota_resume_contracts.schema.json#/$defs/QuotaResumeConsentRequest` -> `Plans/scheduling_and_quota_resume_contracts.schema.json#/$defs/QuotaResumeConsentResult` | `handler_unavailable`; owner typed result, receipt and projection only; expected_event_types resolved by the owner event table below |
| `cmd.chat.thread.regenerate_title` | `Plans/assistant-chat-design.md` | `handlers::assistant_chat::thread_regenerate_title` | `Plans/assistant_chat_contracts.schema.json#/$defs/ThreadTitleRegenerateRequest` -> `Plans/assistant_chat_contracts.schema.json#/$defs/ThreadTitleGenerationResult` | `handler_unavailable`; owner typed result, receipt and projection only; expected_event_types resolved by the owner event table below |
| `cmd.chat.teach.capture` | `Plans/assistant-memory-subsystem.md` | `handlers::assistant_memory::teach_capture` | `Plans/assistant_memory_contracts.schema.json#/$defs/TeachCaptureRequest` -> `Plans/assistant_memory_contracts.schema.json#/$defs/TeachCaptureResult` | `handler_unavailable`; owner typed result, receipt and projection only; expected_event_types resolved by the owner event table below |
| `cmd.chat.teach.confirm` | `Plans/assistant-memory-subsystem.md` | `handlers::assistant_memory::teach_confirm` | `Plans/assistant_memory_contracts.schema.json#/$defs/TeachConfirmRequest` -> `Plans/assistant_memory_contracts.schema.json#/$defs/TeachConfirmResult` | `handler_unavailable`; owner typed result, receipt and projection only; expected_event_types resolved by the owner event table below |
| `cmd.chat.teach.cancel` | `Plans/assistant-memory-subsystem.md` | `handlers::assistant_memory::teach_cancel` | `Plans/assistant_memory_contracts.schema.json#/$defs/TeachCancelRequest` -> `Plans/assistant_memory_contracts.schema.json#/$defs/TeachCancelResult` | `handler_unavailable`; owner typed result, receipt and projection only; expected_event_types resolved by the owner event table below |
| `cmd.chat.teach.open_memory` | `Plans/assistant-memory-subsystem.md` | `handlers::assistant_memory::teach_open_memory` | `Plans/assistant_memory_contracts.schema.json#/$defs/MemoryRoute` -> `Plans/assistant_memory_contracts.schema.json#/$defs/RouteResult` | `handler_unavailable`; owner typed result, receipt and projection only; `expected_event_types=[]` |
| `cmd.chat.eli5.set` | `Plans/assistant-chat-design.md` | `handlers::assistant_chat::eli5_set` | `Plans/assistant_chat_contracts.schema.json#/$defs/ELI5ThreadOverrideRequest` -> `Plans/assistant_chat_contracts.schema.json#/$defs/ELI5ThreadOverrideResult` | `handler_unavailable`; owner typed result, receipt and projection only; expected_event_types resolved by the owner event table below |
| `cmd.browser.capture.full_to_chat` | `Plans/Section15_MVP_Promoted_Features_Spec.md` | `handlers::browser_runtime::capture_full_to_chat` | `Plans/section15_browser_program_contracts.schema.json#/$defs/BrowserActionRequestV2` -> `Plans/section15_browser_program_contracts.schema.json#/$defs/BrowserActionResultV2` | `handler_unavailable`; owner typed result, receipt and projection only; expected_event_types resolved by the owner event table below |
| `cmd.browser.capture.region_to_chat` | `Plans/Section15_MVP_Promoted_Features_Spec.md` | `handlers::browser_runtime::capture_region_to_chat` | `Plans/section15_browser_program_contracts.schema.json#/$defs/BrowserActionRequestV2` -> `Plans/section15_browser_program_contracts.schema.json#/$defs/BrowserActionResultV2` | `handler_unavailable`; owner typed result, receipt and projection only; expected_event_types resolved by the owner event table below |
| `cmd.browser.component.pick` | `Plans/Section15_MVP_Promoted_Features_Spec.md` | `handlers::browser_runtime::component_pick` | `Plans/browser_capture_contracts.schema.json#/$defs/BrowserComponentPickRequest` -> `Plans/browser_capture_contracts.schema.json#/$defs/BrowserComponentPickResult` | `handler_unavailable`; owner typed result, receipt and projection only; expected_event_types resolved by the owner event table below |
| `cmd.browser.component.send_now` | `Plans/Section15_MVP_Promoted_Features_Spec.md` | `handlers::browser_runtime::component_send_now` | `Plans/browser_capture_contracts.schema.json#/$defs/BrowserComponentSendRequest` -> `Plans/browser_capture_contracts.schema.json#/$defs/MessageAdmissionResult` | `handler_unavailable`; owner typed result, receipt and projection only; expected_event_types resolved by the owner event table below |
| `cmd.browser.component.add_to_composer` | `Plans/Section15_MVP_Promoted_Features_Spec.md` | `handlers::browser_runtime::component_add_to_composer` | `Plans/browser_capture_contracts.schema.json#/$defs/BrowserComponentComposerRequest` -> `Plans/browser_capture_contracts.schema.json#/$defs/ComposerBufferResult` | `handler_unavailable`; owner typed result, receipt and projection only; expected_event_types resolved by the owner event table below |
| `cmd.browser.component.insert_at_cursor` | `Plans/Section15_MVP_Promoted_Features_Spec.md` | `handlers::browser_runtime::component_insert_at_cursor` | `Plans/browser_capture_contracts.schema.json#/$defs/BrowserComponentComposerRequest` -> `Plans/browser_capture_contracts.schema.json#/$defs/ComposerBufferResult` | `handler_unavailable`; owner typed result, receipt and projection only; expected_event_types resolved by the owner event table below |
| `cmd.browser.component.mode.set_default` | `Plans/Section15_MVP_Promoted_Features_Spec.md` | `handlers::browser_runtime::component_mode_set_default` | `Plans/browser_capture_contracts.schema.json#/$defs/BrowserComponentModeRequest` -> `Plans/browser_capture_contracts.schema.json#/$defs/SettingsTransactionResult` | `handler_unavailable`; owner typed result, receipt and projection only; expected_event_types resolved by the owner event table below |
| `cmd.browser.devtools.open` | `Plans/Section15_MVP_Promoted_Features_Spec.md` | `handlers::browser_runtime::devtools_open` | `Plans/section15_browser_program_contracts.schema.json#/$defs/BrowserDevToolsOpenRequest` -> `Plans/section15_browser_program_contracts.schema.json#/$defs/BrowserDevToolsOpenResultV1` (navigation wrapper; the typed route result; C-FIX79 decision 2026-11-24) | `handler_unavailable`; owner typed result, receipt and projection only; `expected_event_types=[]` |

All owner-authored contract schema documents referenced in the table must exist and validate before any row leaves `handler_unavailable`. Naming them here does not create them. Registration records the schema references. Schema creation, storage key admission and EventRecord admission remain with their respective owners.

### Typed error vocabulary

Every command in this wave returns one of the shared owner error kinds `invalid_request`, `owner_unavailable`, `command_not_registered`, `permission_denied`, `stale_revision`, `stale_currentness`, `target_not_found`, `precondition_failed`, `idempotency_conflict`, `quota_exhausted`, `manual_stop_latched`, or `cancelled`, or one of the exact owner-specific kinds that the single owner document named by its row closes for that command - the Goal, To-Do, Back Seat Driver and Scheduling and quota resume lists are such sets - and no kind outside those two sets. A failure stays a failure: it never advances a Goal, Plan, To-Do, workflow, BSD assignment, or schedule, and never returns a success-shaped receipt. `manual_stop_latched` is terminal against every scheduled or quota-driven auto-resume path and can only be cleared by an explicit user action.

### Semantic event candidates requiring Event Authority adjudication

The redesign proposes sixty-seven semantic event names. None of them is registered. No owner may emit any of them until the central EventRecord catalog admits the name and its payload schema, and until then the owning command records only its typed result, receipt, and projection.

| Proposed owner | Event names | Authority status |
|---|---|---|
| `Plans/Goal_Runtime_System.md` | `goal.created`, `goal.updated`, `goal.paused`, `goal.resumed`, `goal.blocked`, `goal.completed`, `goal.cancelled`, `goal.continuation_evaluated` | `requires_central_adjudication` |
| `Plans/Assistant_Plan_Runtime.md` | `assistant_plan.created`, `assistant_plan.version_created`, `assistant_plan.build_started`, `assistant_plan.completed`, `assistant_plan.cancelled`, `assistant_plan.exported`, `assistant_plan.wizard_handoff_created`, `assistant_plan.schedule_invalidated` | `requires_central_adjudication` |
| `Plans/ToDo_Runtime.md` | `todo.created`, `todo.updated`, `todo.work_bound`, `todo.status_changed`, `todo.dependency_changed`, `todo.reordered`, `todo.removed_from_current_list` | `requires_central_adjudication` |
| `Plans/Collaborative_Workflows.md` | `collaboration.created`, `collaboration.started`, `collaboration.paused`, `collaboration.resumed`, `collaboration.cancelled`, `collaboration.completed`, `collaboration.participant_started`, `collaboration.participant_completed`, `collaboration.message_added`, `collaboration.artifact_added`, `collaboration.configuration_changed`, `brainstorm.proposal_added`, `brainstorm.vote_added`, `brainstorm.plan_synthesized`, `review.finding_added`, `review.finding_dispositioned`, `review.artifact_finalized` | `requires_central_adjudication` |
| `Plans/Back_Seat_Driver.md` | `bsd.policy_changed`, `bsd.workflow_binding_created`, `bsd.assignment_started`, `bsd.assignment_paused`, `bsd.assignment_resumed`, `bsd.assignment_stopped`, `bsd.review_started`, `bsd.finding_held`, `bsd.finding_reconfirmed`, `bsd.finding_cleared`, `bsd.advice_emitted`, `bsd.finding_suppressed`, `bsd.review_failed`, `bsd.review_timed_out`, `bsd.output_quarantined` | `requires_central_adjudication` |
| `Plans/Scheduling_and_Quota_Resume.md` | `scheduled_dispatch.created`, `scheduled_dispatch.updated`, `scheduled_dispatch.cancelled`, `scheduled_dispatch.dispatched`, `scheduled_dispatch.held`, `scheduled_dispatch.failed`, `execution_window.created`, `execution_window.updated`, `execution_window.invalidated`, `runtime.quota_wait_started`, `runtime.quota_resume_consent_changed`, `runtime.quota_resume_attempted` | `requires_central_adjudication` |

### Runtime record families requiring central storage adjudication

The redesign proposes the following runtime record families. Each names a payload-semantics owner. Storage owns physical binding, replay, retention, indexes, and projector checkpoints, and no writer is admitted until `Plans/storage-plan.md` and the Contracts owner register the family.

| Record schema_id | Payload-semantics owner | Registration status |
|---|---|---|
| `pm.chat.composer_buffer.v1` | `Plans/storage-plan.md` | `required` |
| `pm.chat.composer_destination.v1` | `Plans/assistant-chat-design.md` | `required` |
| `pm.chat.scheduled_message_snapshot.v1` | `Plans/Scheduling_and_Quota_Resume.md` | `required` |
| `pm.chat.attachment_ref.v2` | `Plans/FileManager.md` | `required` |
| `pm.chat.attachment_materialization.v1` | `Plans/Prompt_Pipeline.md` | `required` |
| `pm.goal.record.v2` | `Plans/Goal_Runtime_System.md` | `required` |
| `pm.goal.revision.v2` | `Plans/Goal_Runtime_System.md` | `required` |
| `pm.goal.continuation.v2` | `Plans/Goal_Runtime_System.md` | `required` |
| `pm.assistant_plan.record.v1` | `Plans/Assistant_Plan_Runtime.md` | `required` |
| `pm.assistant_plan.document_revision.v1` | `Plans/Assistant_Plan_Runtime.md` | `required` |
| `pm.assistant_plan.deep_ledger_session.v1` | `Plans/Planning_Ledger_System.md` | `required` |
| `pm.assistant_plan.planunit_bundle.v1` | `Plans/Plan_Document_System.md` | `required` |
| `pm.assistant_plan.run.v1` | `Plans/Assistant_Plan_Runtime.md` | `required` |
| `pm.assistant_plan.adherence.v1` | `Plans/Assistant_Plan_Runtime.md` | `required` |
| `pm.chat.todo_item.v2` | `Plans/ToDo_Runtime.md` | `required` |
| `pm.chat.todo_work_binding.v1` | `Plans/ToDo_Runtime.md` | `required` |
| `pm.chat.todo_transition.v1` | `Plans/ToDo_Runtime.md` | `required` |
| `pm.collaboration.definition.v1` | `Plans/Collaborative_Workflows.md` | `required` |
| `pm.collaboration.participant_spec.v1` | `Plans/Collaborative_Workflows.md` | `required` |
| `pm.collaboration.run.v1` | `Plans/Collaborative_Workflows.md` | `required` |
| `pm.collaboration.message.v1` | `Plans/Collaborative_Workflows.md` | `required` |
| `pm.brainstorm.question_bank.v1` | `Plans/Collaborative_Workflows.md` | `required` |
| `pm.brainstorm.proposal.v1` | `Plans/Collaborative_Workflows.md` | `required` |
| `pm.brainstorm.vote.v1` | `Plans/Collaborative_Workflows.md` | `required` |
| `pm.review.target_pack.v1` | `Plans/Collaborative_Workflows.md` | `required` |
| `pm.review.finding.v1` | `Plans/Collaborative_Workflows.md` | `required` |
| `pm.research.capability_provisioning.v1` | `Plans/Shared_Integration_Runtime.md` | `required` |
| `pm.bsd.policy.v1` | `Plans/Back_Seat_Driver.md` | `required` |
| `pm.bsd.workflow_binding.v1` | `Plans/Back_Seat_Driver.md` | `required` |
| `pm.bsd.assignment.v1` | `Plans/Back_Seat_Driver.md` | `required` |
| `pm.bsd.review_cycle.v1` | `Plans/Back_Seat_Driver.md` | `required` |
| `pm.bsd.finding.v1` | `Plans/Back_Seat_Driver.md` | `required` |
| `pm.bsd.quarantine.v1` | `Plans/Back_Seat_Driver.md` | `required` |
| `pm.execution.schedule.v1` | `Plans/Scheduling_and_Quota_Resume.md` | `required` |
| `pm.runtime.quota_resume_consent.v1` | `Plans/Scheduling_and_Quota_Resume.md` | `required` |
| `pm.browser.element_context.v1` | `Plans/Section15_MVP_Promoted_Features_Spec.md` | `required` |
| `pm.browser.component_instruction_item.v1` | `Plans/Section15_MVP_Promoted_Features_Spec.md` | `required` |
| `pm.chat.thread_title_policy.v1` | `Plans/Settings_System.md` | `required` |
| `pm.chat.thread_title_generation.v1` | `Plans/Models_System.md` | `required` |

### CS-078 - Assistant Redesign Central Contract, Event, And Record Registration

```yaml
plan_unit_id: CS-078
unit_type: command_registry
status: accepted
owner_doc: Plans/Commands_System.md
canonical_text: 'The Puppet Master Assistant redesign registers eighty-four exact command contracts across
  eleven owner documents, each with one typed request, one typed result, and one sole future handler, plus
  a shared typed error vocabulary of invalid_request, owner_unavailable, command_not_registered, permission_denied,
  stale_revision, stale_currentness, target_not_found, precondition_failed, idempotency_conflict, quota_exhausted,
  manual_stop_latched, and cancelled, which the single owner document named by a row may widen only with the exact
  owner-specific kinds that document closes for that command. cmd.chat.goal.start, cmd.chat.goal.update, and cmd.bsd.set are pre-existing
  registrations whose contracts are revised in place with no peer row and no second handler. Sixty-seven semantic
  event names and thirty-nine runtime record families are proposed and remain requires_central_adjudication;
  no owner may emit an event or admit a storage writer until Event Authority and storage registration close
  for that name. Every route stays handler_unavailable, and a typed contract plus a catalog row plus a production-intent
  wiring row prove design closure and prove nothing about a native dispatcher, handler execution, rendered
  control, receipt, storage write, or runtime readiness.


  Current projects-refresh contract: All six Plan/Deep Plan strategies, exact approved versions, agent/goal_driven/Crew
  Build, Build At and scheduled messages/tasks work in app scope through existing owners. Only Planning Wizard,
  PRD Builder and Orchestrator retain no-project workflow gates; Project-native actions still require actual
  targets. Build At atomically commits one frozen schedule/window, creates no run, and never dispatches execution_window.create
  a second time. Server-owned timers preserve DST/grace/missed-policy/idempotency, frozen text/attachments/target
  version and fresh authority/Stop checks. App operational pause has independent real Server custody and user-only
  clear, never a Settings value or missing-as-off. N25 stops/fences source work and explicitly re-admits mapped
  frozen targets with fresh consent/epochs; no automatic resume, latest-version substitution or duplicate occurrence.
  The exact consumer contract is UCC-219/WM-105 and Plans/projects_refresh_command_bindings.json. Historical
  schema/hash/replay resources and all unrelated PM7 service/FO-22/motion/auth/identity clauses remain as specified;
  unavailable handlers remain handler_unavailable.'
gui_related: true
gui_classification_reason: Every registered command has named GUI consumers whose availability and disabled
  reason depend on these contracts.
depends_on:
- CS-077
- UCC-156
unblocks: []
acceptance_criteria:
- All eighty-four commands carry one owner, one typed request, one typed result, and one sole future handler.
- The three pre-existing IDs are revised in place with no duplicate registration or handler.
- A failure never advances a Goal, Plan, To-Do, workflow, BSD assignment, or schedule and never returns a success-shaped
  receipt.
- manual_stop_latched is terminal against every scheduled or quota-driven auto-resume path.
- All sixty-seven events and thirty-nine record families remain unregistered until central adjudication closes.
- Validate application versus actual Project-target cases, original exact Project replay, stale scope/preview/permission/Stop/return
  refusal and the exact command/local/tool binding from UCC-219; no native/event/governance proof follows from
  static closure.
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
- python3 scripts/pm-plans-verify.py validate-wiring-matrix
- python3 scripts/pm-plans-verify.py run-gates
risk_class: unregistered_emission_or_simulated_command_success
reasoning_tier: high
context_scope: assistant_redesign_central_registration
implementation_surfaces:
- Plans/Commands_System.md
- Plans/UI_Command_Catalog.md
- Plans/Wiring_Matrix.production.json
- Plans/storage-plan.md
node_compile_hint:
  mode: static_central_command_registration_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- pm-assistant-implementation-2026-09-02-recovered:machine/commands.json
- pm-assistant-implementation-2026-09-02-recovered:machine/events.json
- pm-assistant-implementation-2026-09-02-recovered:machine/runtime_records.json
- pm-assistant-implementation-2026-09-02-recovered:DRY-003
- source_ref:chat:2026-11-03-projects-pass2-approved
preserved_exact_tokens:
- handler_unavailable
- command_not_registered
- requires_central_adjudication
- manual_stop_latched
negative_constraints:
- Do not emit a proposed event before Event Authority admits its name and payload schema.
- Do not admit a storage writer before the record family is registered.
- Do not return a success-shaped receipt for a failed command.
- Do not replace a required real target with focus, a synthetic Project, an empty identity or borrowed app/source
  authority.
owner_hints:
- Plans/Commands_System.md
```
