from dataclasses import asdict
from pathlib import Path

from lcs_demo.training import play_greedy, random_agent_pipes
from lcs_demo.ui.scenarios import DEMO_SEED, prepared_session, stored_session
from lcs_demo.xcs.agent import finish_episode, run_step

PRETRAINED = Path(__file__).parent.parent / "assets" / "pretrained.json"


def test_stored_session_is_reproducible() -> None:
    first, second = stored_session(PRETRAINED), stored_session(PRETRAINED)
    assert first.env.observe() == second.env.observe()
    assert [asdict(c) for c in first.learner.population] == [
        asdict(c) for c in second.learner.population
    ]
    assert first.rng.random() == second.rng.random()


def test_prepared_session_shows_covering_ga_and_update() -> None:
    session = prepared_session(PRETRAINED)
    traces = []
    for _ in range(2):
        traces.append(
            run_step(session.learner, session.env, session.config, session.rng, explore=False)
        )
        if session.env.end_of_problem():
            finish_episode(session.learner, session.env)
    first, second = traces
    assert first.covered
    assert second.updates and second.ga_events
    low, high = sorted(p for p in first.prediction_array if p is not None)
    assert high - low > 50


def test_prepared_session_does_not_change_the_file() -> None:
    before = PRETRAINED.read_bytes()
    prepared = prepared_session(PRETRAINED)
    assert PRETRAINED.read_bytes() == before
    assert len(prepared.learner.population) < len(stored_session(PRETRAINED).learner.population)


def test_demo_seed_agent_flies_far() -> None:
    session = stored_session(PRETRAINED)
    pipes, _ = play_greedy(session.learner.population, session.env.config, DEMO_SEED)
    assert pipes >= 50


def test_demo_seed_random_agent_falls() -> None:
    session = stored_session(PRETRAINED)
    assert random_agent_pipes(session.env.config, [DEMO_SEED]) == [0]
