from datetime import date

from jobhunt.cli import EXIT_OK, main
from jobhunt.panel import parse_pipeline, render_panel
from jobhunt.tracker import Tracker


def test_parse_pipeline_uses_latest_tagged_note():
    notes = (
        "2026-01-01: pipeline=aguardando_aprovacao; next=old step"
        " | 2026-01-02: plain note"
        " | 2026-01-03: pipeline=teste_solicitado; next=do the test; due=unknown"
    )
    info = parse_pipeline(notes)
    assert info["pipeline"] == "teste_solicitado"
    assert info["next"] == "do the test"
    assert parse_pipeline("2026-01-01: no tags here") == {}
    assert parse_pipeline("") == {}


def test_panel_groups_by_what_needs_the_user(tmp_path):
    t = Tracker(tmp_path / "t.csv")
    t.add("Acme", "PM", on="2026-01-01", note="pipeline=teste_solicitado; next=do the <test>")
    t.add("Globex", "PM", on="2026-01-01", note="pipeline=aguardando_retorno; next=wait")
    t.add("Initech", "PM", stage="interviewing", note="pipeline=entrevista_convidada; next=book a slot")
    t.add("Hooli", "PM", stage="pending", note="login needed")
    t.add("Umbrella", "PM", stage="rejected")
    page = render_panel(t.load(), lang="en", ref=date(2026, 2, 1))
    assert "Interviews (1)" in page
    assert "Do now (1)" in page
    assert "Waiting for a reply (1)" in page
    assert "Other pending (1)" in page
    assert "Rejected (1)" in page
    assert "<b>2</b>Applications sent" in page
    assert "<b>3</b>Active processes" in page
    assert "do the &lt;test&gt;" in page  # escaped, never raw HTML
    assert page.index("Initech") < page.index("Acme")  # interviews before tests


def test_panel_labels_in_portuguese(tmp_path):
    t = Tracker(tmp_path / "t.csv")
    t.add("Acme", "PM", stage="pending", note="pipeline=aguardando_codigo; next=digitar código")
    page = render_panel(t.load(), lang="pt-BR", ref=date(2026, 2, 1))
    assert "Fazer agora (1)" in page
    assert "digitar código" in page


def test_panel_rejects_unsafe_links(tmp_path):
    t = Tracker(tmp_path / "t.csv")
    t.add("Evil", "PM", url="javascript:alert(1)", stage="pending", note="pipeline=aguardando_aprovacao")
    page = render_panel(t.load(), lang="en")
    assert "javascript:" not in page


def test_panel_command_writes_file(tmp_path, monkeypatch):
    home = tmp_path / "me"
    monkeypatch.setenv("JOBHUNT_HOME", str(home))
    monkeypatch.setenv("NO_COLOR", "1")
    assert main(["init"]) == EXIT_OK
    assert main(["panel", "--lang", "en"]) == EXIT_OK
    assert (home / "panel.html").read_text().startswith("<!doctype html>")


def test_panel_links_prep_notes(tmp_path):
    t = Tracker(tmp_path / "t.csv")
    row = t.add("Acme", "PM", stage="interviewing", note="pipeline=entrevista_agendada; next=talk")
    page = render_panel(t.load(), lang="pt", prep={row["id"]: f"prep/{row['id']}.html"})
    assert f'href="prep/{row["id"]}.html"' in page
    assert "Preparação" in page


def test_panel_command_finds_prep_files(tmp_path, monkeypatch):
    home = tmp_path / "me"
    monkeypatch.setenv("JOBHUNT_HOME", str(home))
    monkeypatch.setenv("NO_COLOR", "1")
    assert main(["init"]) == EXIT_OK
    assert main(["track", "add", "--company", "Acme", "--role", "PM", "--stage", "interviewing"]) == EXIT_OK
    (home / "prep").mkdir()
    (home / "prep" / "acme-pm.html").write_text("<p>notes</p>")
    assert main(["panel", "--lang", "en"]) == EXIT_OK
    assert 'href="prep/acme-pm.html"' in (home / "panel.html").read_text()


def test_recruiter_contact_is_a_user_action(tmp_path):
    t = Tracker(tmp_path / "t.csv")
    t.add("Acme", "Lead", on="2026-01-01", note="pipeline=contato_recrutador; next=reply to recruiter")
    page = render_panel(t.load(), lang="en", ref=date(2026, 2, 1))
    assert "Do now (1)" in page
    assert "reply to recruiter" in page


def test_panel_renders_https_action_links_only(tmp_path):
    t = Tracker(tmp_path / "t.csv")
    t.add(
        "Acme",
        "PM",
        stage="pending",
        note="pipeline=teste_solicitado; next=do test; link=https://mail.google.com/mail/u/0/#search/acme",
    )
    t.add("Evil", "PM", stage="pending", note="pipeline=teste_solicitado; next=x; link=javascript:alert(1)")
    page = render_panel(t.load(), lang="pt")
    assert 'href="https://mail.google.com/mail/u/0/#search/acme"' in page
    assert "Abrir e-mail" in page
    assert "javascript:" not in page


def test_markdown_export_mirrors_sections_and_strips_contacts(tmp_path):
    from jobhunt.panel import render_markdown

    t = Tracker(tmp_path / "t.csv")
    t.add(
        "Acme",
        "PM",
        stage="pending",
        note="pipeline=teste_solicitado; next=call jane@acme.com or +55 11 91234-5678",
    )
    t.add("Globex", "PM | Lead", on="2026-01-01")
    t.add("Umbrella", "PM", stage="rejected")
    md = render_markdown(t.load(), lang="pt", ref=date(2026, 2, 1))
    assert md.startswith("# Painel da busca de emprego")
    assert "## Fazer agora (1)" in md
    assert "## Aguardando retorno (1)" in md
    assert "## Rejeitadas (1)" in md
    assert "jane@acme.com" not in md and "91234" not in md
    assert "PM / Lead" in md


def test_panel_command_writes_markdown_and_button(tmp_path, monkeypatch):
    home = tmp_path / "me"
    monkeypatch.setenv("JOBHUNT_HOME", str(home))
    monkeypatch.setenv("NO_COLOR", "1")
    assert main(["init"]) == EXIT_OK
    assert main(["panel", "--lang", "pt"]) == EXIT_OK
    assert (home / "panel.md").read_text().startswith("# Painel")
    assert "href='panel.md' download" in (home / "panel.html").read_text()


def test_discarded_rows_never_need_you_and_show_their_reason(tmp_path):
    t = Tracker(tmp_path / "t.csv")
    row = t.add("Acme", "PM", stage="pending", note="pipeline=aguardando_verificacao_humana; next=login")
    t.update(row["id"], stage="skipped", note="Descartada 30/11: diploma obrigatório")
    page = render_panel(t.load(), lang="pt", ref=date(2026, 2, 1))
    assert "Fazer agora (0)" in page
    assert "Descartadas (1)" in page
    assert "Descartada 30/11: diploma obrigatório" in page
    assert "<b>1</b>Descartadas" in page


def test_do_now_groups_by_blocker_and_low_priority_is_separate(tmp_path):
    t = Tracker(tmp_path / "t.csv")
    t.add("A", "PM", stage="pending", note="pipeline=aguardando_verificacao_humana; cat=login; next=log in")
    t.add(
        "B", "PM", stage="pending", note="pipeline=aguardando_aprovacao; cat=consentimento; next=accept terms"
    )
    t.add(
        "C",
        "PM",
        stage="pending",
        note="pipeline=aguardando_aprovacao; cat=baixa_prioridade; next=review later",
    )
    page = render_panel(t.load(), lang="pt", ref=date(2026, 2, 1))
    assert "Fazer agora (2)" in page
    assert "Login ou intervenção manual (1)" in page
    assert "Consentimento obrigatório (1)" in page
    assert "Baixa prioridade (sem envio autônomo) (1)" in page
    assert page.index("Login ou") < page.index("Consentimento obrigatório")


def test_metrics_distinguish_sent_confirmed_and_interviews(tmp_path):
    t = Tracker(tmp_path / "t.csv")
    t.add("A", "PM", on="2026-01-01", note="portal confirmation received")
    t.add("B", "PM", on="2026-01-02", note="clicked submit, no receipt yet")
    c = t.add("C", "PM", on="2026-01-03")
    t.update(c["id"], stage="interviewing", note="pipeline=entrevista_agendada; next=talk")
    d = t.add("D", "PM", on="2026-01-04")
    t.update(d["id"], stage="interviewing", note="pipeline=entrevista_realizada; cat=terceiros; next=wait")
    t.add("E", "PM", stage="pending")
    md = __import__("jobhunt.panel", fromlist=["x"]).render_markdown(
        t.load(), lang="en", ref=date(2026, 2, 1)
    )
    assert "- Opportunities discovered: 5" in md
    assert "- Applications sent: 4" in md
    assert "- Applications confirmed: 1" in md
    assert "- Interviews done: 1" in md
    assert "- Interviews scheduled: 1" in md
    assert "## Definitions" in md


def test_last_check_uses_verificado_field(tmp_path):
    t = Tracker(tmp_path / "t.csv")
    t.add(
        "A",
        "PM",
        stage="pending",
        note="pipeline=aguardando_aprovacao; cat=fato; next=x; verificado=2026-11-30 recon",
    )
    page = render_panel(t.load(), lang="pt", ref=date(2026, 12, 1))
    assert "Última verificação" in page
    assert "2026-11-30" in page


def test_linkedin_rows_go_to_manual_queue(tmp_path):
    t = Tracker(tmp_path / "t.csv")
    t.add("Acme", "PM", url="https://www.linkedin.com/jobs/view/1", stage="pending", note="manual only")
    page = render_panel(t.load(), lang="pt", ref=date(2026, 2, 1))
    assert "Fila manual do LinkedIn (1)" in page
    assert "Outras pendências" not in page


def test_panel_lists_discovered_leads_not_in_tracker(tmp_path):
    t = Tracker(tmp_path / "t.csv")
    t.add("Acme", "PM", url="https://acme.gupy.io/job/1", stage="pending")
    leads = [
        {
            "company": "Acme",
            "title": "PM",
            "url": "https://acme.gupy.io/job/1",
            "relevance": 9,
            "first_seen": "2026-11-30",
        },
        {
            "company": "Beta",
            "title": "Product Lead",
            "url": "https://beta.gupy.io/job/2",
            "relevance": 12,
            "first_seen": "2026-11-30",
        },
    ]
    page = render_panel(t.load(), lang="pt", ref=date(2026, 12, 1), discovered=leads)
    assert "Descobertas, a qualificar (1)" in page
    assert "Beta, Product Lead" in page
