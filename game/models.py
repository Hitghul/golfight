from django.contrib.auth.models import User
from django.db import models


class Map(models.Model):
    name = models.CharField(max_length=50)
    json_file = models.CharField(max_length=255, unique=True)

    def __str__(self):
        return self.name


class Session(models.Model):
    players = models.ManyToManyField(User, through="Participation")
    started_at = models.DateTimeField(auto_now_add=True)
    ended_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-started_at"]

    def __str__(self):
        return f"Session {self.pk}"


class Participation(models.Model):
    player = models.ForeignKey(User, on_delete=models.CASCADE)
    session = models.ForeignKey(Session, on_delete=models.CASCADE)
    role = models.CharField(
        max_length=2, choices=[("J1", "Player 1"), ("J2", "Player 2")]
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["player", "session"], name="unique_participation"
            )
        ]

    def __str__(self):
        return f"{self.role} of session {self.session_id}"


class Round(models.Model):
    session = models.ForeignKey(Session, on_delete=models.CASCADE)
    map = models.ForeignKey(Map, on_delete=models.PROTECT)
    winner = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    round_number = models.PositiveIntegerField()
    strokes_j1 = models.PositiveIntegerField(default=0)
    strokes_j2 = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["session", "round_number"]
        constraints = [
            models.UniqueConstraint(
                fields=["session", "round_number"], name="unique_round_number"
            )
        ]

    def __str__(self):
        return f"Round {self.round_number} of session {self.session_id}"
