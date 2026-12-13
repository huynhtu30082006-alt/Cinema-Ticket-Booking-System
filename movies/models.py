from django.db import models


class Movie(models.Model):
    title = models.CharField(max_length=200, unique=True)
    description = models.TextField(blank=True)
    duration = models.PositiveIntegerField(help_text="Duration in minutes")

    def __str__(self):
        return self.title
