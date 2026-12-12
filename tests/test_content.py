import pytest
import yaml

from portfolio import content as content_module
from portfolio.models import Experience, Project, Recognition, SkillGroup


def test_content_file_is_valid():
    data = content_module.load()
    assert data["projects"], "at least one project is required"


def test_every_project_has_both_languages():
    data = content_module.load()
    for project in data["projects"]:
        for field in ("domain", "summary", "problem", "solution", "role"):
            assert project.get(f"{field}_pt"), f"{project['slug']}: {field}_pt missing"
            assert project.get(f"{field}_en"), f"{project['slug']}: {field}_en missing"
        assert len(project.get("highlights_pt", [])) == len(project.get("highlights_en", []))


def test_sync_mirrors_yaml(content):
    data = content_module.load()
    assert Project.objects.count() == len(data["projects"])
    assert Experience.objects.count() == len(data["experience"])
    assert SkillGroup.objects.count() == len(data["skills"])
    assert Recognition.objects.count() == len(data["recognition"])


def test_sync_is_idempotent_and_removes_stale_projects(content, tmp_path):
    Project.objects.create(slug="stale", name="Stale", status="prototype", year="2020", domain_pt="x", summary_pt="x")
    content_module.sync(content_module.load())
    assert not Project.objects.filter(slug="stale").exists()


def test_invalid_status_is_rejected(tmp_path):
    data = content_module.load()
    data["projects"][0]["status"] = "launched"
    path = tmp_path / "bad.yaml"
    path.write_text(yaml.safe_dump(data, allow_unicode=True), encoding="utf-8")
    with pytest.raises(content_module.ContentError):
        content_module.load(path)


def test_unknown_field_is_rejected(db):
    data = content_module.load()
    data["projects"][0]["colour"] = "blue"
    with pytest.raises(content_module.ContentError):
        content_module.sync(data)
