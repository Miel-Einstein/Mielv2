from django.apps import AppConfig


class EventsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "events"
    verbose_name = "Miel — événements"

    def ready(self):
        from django.db.models.signals import post_migrate, post_save

        from events import signals  # noqa: F401
        post_migrate.connect(signals.load_help_if_empty, sender=self)
        post_save.connect(signals.clear_config_cache, sender="events.SiteConfig")

        # Planificateur intégré : les tâches de fond se lancent juste après une requête (voir events/scheduler.py)
        from django.core.signals import request_finished

        from events import scheduler
        request_finished.connect(scheduler.on_request_finished, dispatch_uid="miel-scheduler")
