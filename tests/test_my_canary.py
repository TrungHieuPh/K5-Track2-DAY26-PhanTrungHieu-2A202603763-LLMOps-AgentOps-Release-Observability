from lab.canary import StickyRouter

SESSIONS = [f"ticket-{i}" for i in range(200)]


def test_cohort_khong_doi_khi_tang_ti_le():
    router = StickyRouter()
    router.set_percent(5)
    first = {s: router.assign(s) for s in SESSIONS}
    for percent in (25, 50, 100):
        router.set_percent(percent)
        assert {s: router.assign(s) for s in SESSIONS} == first
    assert router.assign("ticket-moi") == "canary"  # session mới dùng tỉ lệ hiện tại


def test_abort_dua_session_moi_ve_stable_va_giu_session_cu():
    router = StickyRouter()
    router.set_percent(50)
    before = {s: router.assign(s) for s in SESSIONS}
    canary = sorted(s for s, cohort in before.items() if cohort == "canary")
    assert canary and router.abort() == canary
    assert all(router.assign(s) == before[s] for s in SESSIONS)  # drain: session cũ không bị đổi
    router.set_percent(100)
    assert router.assign("ticket-sau-abort") == "stable"
