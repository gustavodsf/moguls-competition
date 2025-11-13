
from django.contrib import admin
from django.db.models import ExpressionWrapper, F, FloatField
from .models import Event, Participant, Score


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ['name', 'date']
    list_filter = ['date']
    search_fields = ['name']
    date_hierarchy = 'date'


@admin.register(Participant)
class ParticipantAdmin(admin.ModelAdmin):
    list_display = ['last_name', 'first_name', 'nation']
    list_filter = ['nation']
    search_fields = ['first_name', 'last_name', 'nation']
    ordering = ['last_name', 'first_name']


@admin.register(Score)
class ScoreAdmin(admin.ModelAdmin):
    list_display = ['participant', 'event', 'turns_score', 'air_score', 'time_score', 'get_total_score']
    list_filter = ['event', 'participant__nation']
    search_fields = ['participant__first_name', 'participant__last_name', 'event__name']
    autocomplete_fields = ['participant', 'event']

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        total_value = ExpressionWrapper(
            F('turns_score') + F('air_score') + F('time_score'),
            output_field=FloatField(),
        )
        return qs.annotate(_total_value=total_value)

    def get_total_score(self, obj):
        return round(obj._total_value, 2)

    get_total_score.short_description = 'Total Score'
    get_total_score.admin_order_field = '_total_value'
