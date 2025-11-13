
from django.db.models import ExpressionWrapper, F, FloatField, Value
from django.db.models.functions import Floor
from django.shortcuts import render, get_object_or_404
from .models import Event, Score


def _ordinal(value: int) -> str:
    suffixes = {1: "st", 2: "nd", 3: "rd"}
    if 10 <= value % 100 <= 20:
        return f"{value}th"
    return f"{value}{suffixes.get(value % 10, 'th')}"


def event_ranking(request, event_id):
    event = get_object_or_404(Event, pk=event_id)
    scores = (
        Score.objects.filter(event=event)
        .select_related('participant')
        .annotate(raw_total=F('turns_score') + F('air_score') + F('time_score'))
        .annotate(
            total=ExpressionWrapper(
                Floor(F('raw_total') * Value(100)) / Value(100),
                output_field=FloatField(),
            )
        )
        .order_by(
            '-total',
            '-air_score',
            '-turns_score',
            'time_score',
            'participant__last_name',
        )
    )
    ranked_scores = []
    for position, score in enumerate(scores, start=1):
        ranked_scores.append({
            'position': position,
            'label': _ordinal(position),
            'score': score,
            'participant': score.participant,
            'total': score.total,
        })
    context = {
        'event': event,
        'ranked_scores': ranked_scores,
    }
    return render(request, 'scoring/event_ranking.html', context)
