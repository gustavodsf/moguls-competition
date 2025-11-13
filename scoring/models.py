
from django.db import models


class Event(models.Model):
    name = models.CharField(max_length=200)
    date = models.DateField()

    class Meta:
        ordering = ['-date', 'name']

    def __str__(self):
        return f"{self.name} ({self.date})"


class Participant(models.Model):
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    nation = models.CharField(max_length=3, blank=True, help_text="3-letter country code (e.g., USA, CAN, FRA)")

    class Meta:
        ordering = ['last_name', 'first_name']

    def __str__(self):
        if self.nation:
            return f"{self.first_name} {self.last_name} ({self.nation})"
        return f"{self.first_name} {self.last_name}"


class Score(models.Model):
    participant = models.ForeignKey(Participant, on_delete=models.CASCADE, related_name='scores')
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name='scores')
    turns_score = models.FloatField(help_text="Score for turns technique")
    air_score = models.FloatField(help_text="Score for aerial maneuvers")
    time_score = models.FloatField(help_text="Score based on run time")

    class Meta:
        unique_together = ['participant', 'event']
        ordering = ['-event__date']

    def __str__(self):
        return f"{self.participant} - {self.event} (Total: {self.total_score})"

    @property
    def total_score(self):
        return self.turns_score + self.air_score + self.time_score
