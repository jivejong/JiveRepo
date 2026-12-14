package com.jivejong.springfieldtalentpipeline.pipeline;

import static org.assertj.core.api.Assertions.assertThat;

import java.util.List;
import java.util.Set;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.Arguments;
import org.junit.jupiter.params.provider.MethodSource;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.statemachine.StateMachine;
import org.springframework.statemachine.config.StateMachineFactory;

/**
 * Checks the configured machine against the transition table in docs/PIPELINE_STATE_MACHINE.md.
 *
 * <p>Context holds only the state machine config - no database involved.
 */
@SpringBootTest(classes = PipelineStateMachineConfig.class)
class PipelineStateMachineConfigTest {

    @Autowired
    private StateMachineFactory<PipelineStage, PipelineEvent> factory;

    /** Exactly the "Allowed transitions" table from docs/PIPELINE_STATE_MACHINE.md. */
    static List<Arguments> documentedTransitionTable() {
        return List.of(
                Arguments.of(
                        PipelineStage.SOURCED,
                        Set.of(
                                PipelineStage.SCREENING,
                                PipelineStage.REJECTED,
                                PipelineStage.WITHDRAWN)),
                Arguments.of(
                        PipelineStage.SCREENING,
                        Set.of(
                                PipelineStage.INTERVIEWING,
                                PipelineStage.REJECTED,
                                PipelineStage.WITHDRAWN)),
                Arguments.of(
                        PipelineStage.INTERVIEWING,
                        Set.of(PipelineStage.OFFER, PipelineStage.REJECTED, PipelineStage.WITHDRAWN)),
                Arguments.of(
                        PipelineStage.OFFER,
                        Set.of(PipelineStage.HIRED, PipelineStage.REJECTED, PipelineStage.WITHDRAWN)),
                Arguments.of(PipelineStage.HIRED, Set.of()),
                Arguments.of(PipelineStage.REJECTED, Set.of()),
                Arguments.of(PipelineStage.WITHDRAWN, Set.of()));
    }

    @ParameterizedTest(name = "{0} allows {1}")
    @MethodSource("documentedTransitionTable")
    void machineMatchesTheDocumentedTable(PipelineStage from, Set<PipelineStage> expected) {
        StateMachine<PipelineStage, PipelineEvent> machine = factory.getStateMachine();
        assertThat(PipelineTransitionRules.allowedFrom(machine, from).keySet())
                .containsExactlyInAnyOrderElementsOf(expected);
    }
}
