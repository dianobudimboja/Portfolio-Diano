from django.core.management.base import BaseCommand, CommandError

from portfolio import content


class Command(BaseCommand):
    help = "Mirror content/portfolio.yaml into the database (projects, experience, skills, recognition)."

    def add_arguments(self, parser):
        parser.add_argument("--check", action="store_true", help="Validate the file without writing.")

    def handle(self, *args, check=False, **options):
        try:
            data = content.load()
        except content.ContentError as exc:
            raise CommandError(str(exc)) from exc
        if check:
            self.stdout.write(self.style.SUCCESS("content/portfolio.yaml is valid."))
            return
        counts = content.sync(data)
        summary = ", ".join(f"{count} {name}" for name, count in counts.items())
        if options["verbosity"] > 0:
            self.stdout.write(self.style.SUCCESS(f"Content synced: {summary}."))
