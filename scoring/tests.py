from datetime import date

from django.test import Client, TestCase
from django.urls import reverse

from .models import Event, Participant, Score


class EventModelTest(TestCase):
    def setUp(self):
        self.event = Event.objects.create(name="World Cup Finals", date=date(2025, 3, 15))

    def test_event_creation(self):
        self.assertEqual(self.event.name, "World Cup Finals")
        self.assertEqual(self.event.date, date(2025, 3, 15))

    def test_event_str(self):
        self.assertEqual(str(self.event), "World Cup Finals (2025-03-15)")


class ParticipantModelTest(TestCase):
    def test_participant_with_nation(self):
        participant = Participant.objects.create(first_name="Mikael", last_name="Kingsbury", nation="CAN")
        self.assertEqual(participant.first_name, "Mikael")
        self.assertEqual(participant.last_name, "Kingsbury")
        self.assertEqual(participant.nation, "CAN")

    def test_participant_without_nation(self):
        participant = Participant.objects.create(first_name="John", last_name="Doe")
        self.assertEqual(participant.nation, "")

    def test_participant_str_with_nation(self):
        participant = Participant.objects.create(first_name="Mikael", last_name="Kingsbury", nation="CAN")
        self.assertEqual(str(participant), "Mikael Kingsbury (CAN)")

    def test_participant_str_without_nation(self):
        participant = Participant.objects.create(first_name="John", last_name="Doe")
        self.assertEqual(str(participant), "John Doe")


class ScoreModelTest(TestCase):
    def setUp(self):
        self.event = Event.objects.create(name="Test Event", date=date(2025, 3, 15))
        self.participant = Participant.objects.create(first_name="Test", last_name="Athlete", nation="USA")

    def test_score_creation(self):
        score = Score.objects.create(
            participant=self.participant,
            event=self.event,
            turns_score=25.5,
            air_score=30.0,
            time_score=20.0,
        )
        self.assertEqual(score.participant, self.participant)
        self.assertEqual(score.event, self.event)
        self.assertEqual(score.turns_score, 25.5)
        self.assertEqual(score.air_score, 30.0)
        self.assertEqual(score.time_score, 20.0)

    def test_total_score_calculation(self):
        score = Score.objects.create(
            participant=self.participant,
            event=self.event,
            turns_score=25.5,
            air_score=30.0,
            time_score=20.0,
        )
        self.assertEqual(score.total_score, 75.5)

    def test_total_score_with_decimals(self):
        score = Score.objects.create(
            participant=self.participant,
            event=self.event,
            turns_score=15.75,
            air_score=22.5,
            time_score=18.25,
        )
        self.assertEqual(score.total_score, 56.5)

    def test_unique_participant_event_constraint(self):
        Score.objects.create(
            participant=self.participant,
            event=self.event,
            turns_score=25.0,
            air_score=30.0,
            time_score=20.0,
        )
        from django.db import IntegrityError

        with self.assertRaises(IntegrityError):
            Score.objects.create(
                participant=self.participant,
                event=self.event,
                turns_score=26.0,
                air_score=31.0,
                time_score=21.0,
            )


class RankingViewTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.event = Event.objects.create(name="Test Championship", date=date(2025, 3, 15))
        self.participant1 = Participant.objects.create(first_name="Alice", last_name="Anderson", nation="USA")
        self.participant2 = Participant.objects.create(first_name="Bob", last_name="Brown", nation="CAN")
        self.participant3 = Participant.objects.create(first_name="Charlie", last_name="Chen", nation="CHN")

    def test_view_url_exists(self):
        response = self.client.get(f'/event/{self.event.id}/ranking/')
        self.assertEqual(response.status_code, 200)

    def test_view_uses_correct_template(self):
        response = self.client.get(reverse('scoring:event_ranking', args=[self.event.id]))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'scoring/event_ranking.html')

    def test_view_with_no_scores(self):
        response = self.client.get(reverse('scoring:event_ranking', args=[self.event.id]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "No scores have been recorded")

    def test_basic_ranking_by_total_score(self):
        Score.objects.create(participant=self.participant1, event=self.event, turns_score=20.0, air_score=25.0, time_score=15.0)
        Score.objects.create(participant=self.participant2, event=self.event, turns_score=25.0, air_score=30.0, time_score=20.0)
        Score.objects.create(participant=self.participant3, event=self.event, turns_score=22.0, air_score=28.0, time_score=18.0)
        response = self.client.get(reverse('scoring:event_ranking', args=[self.event.id]))
        ranked_scores = response.context['ranked_scores']
        self.assertEqual(ranked_scores[0]['participant'], self.participant2)
        self.assertEqual(ranked_scores[0]['position'], 1)
        self.assertEqual(ranked_scores[1]['participant'], self.participant3)
        self.assertEqual(ranked_scores[1]['position'], 2)
        self.assertEqual(ranked_scores[2]['participant'], self.participant1)
        self.assertEqual(ranked_scores[2]['position'], 3)

    def test_tie_breaking_by_air_score(self):
        Score.objects.create(participant=self.participant1, event=self.event, turns_score=20.0, air_score=25.0, time_score=15.0)
        Score.objects.create(participant=self.participant2, event=self.event, turns_score=15.0, air_score=30.0, time_score=15.0)
        response = self.client.get(reverse('scoring:event_ranking', args=[self.event.id]))
        ranked_scores = response.context['ranked_scores']
        self.assertEqual(ranked_scores[0]['participant'], self.participant2)
        self.assertEqual(ranked_scores[1]['participant'], self.participant1)

    def test_tie_breaking_by_turns_score(self):
        Score.objects.create(participant=self.participant1, event=self.event, turns_score=20.0, air_score=25.0, time_score=15.0)
        Score.objects.create(participant=self.participant2, event=self.event, turns_score=25.0, air_score=25.0, time_score=10.0)
        response = self.client.get(reverse('scoring:event_ranking', args=[self.event.id]))
        ranked_scores = response.context['ranked_scores']
        self.assertEqual(ranked_scores[0]['participant'], self.participant2)
        self.assertEqual(ranked_scores[1]['participant'], self.participant1)

    def test_tie_breaking_by_time_score(self):
        Score.objects.create(
            participant=self.participant1,
            event=self.event,
            turns_score=20.0,
            air_score=25.0,
            time_score=15.004,
        )
        Score.objects.create(
            participant=self.participant2,
            event=self.event,
            turns_score=20.0,
            air_score=25.0,
            time_score=15.009,
        )
        response = self.client.get(reverse('scoring:event_ranking', args=[self.event.id]))
        ranked_scores = response.context['ranked_scores']
        self.assertEqual(ranked_scores[0]['participant'], self.participant1)
        self.assertEqual(ranked_scores[0]['total'], ranked_scores[1]['total'])
        self.assertLess(ranked_scores[0]['score'].time_score, ranked_scores[1]['score'].time_score)

    def test_tie_breaking_by_last_name(self):
        participant_z = Participant.objects.create(first_name="Zara", last_name="Zulu", nation="USA")
        participant_a = Participant.objects.create(first_name="Amy", last_name="Alpha", nation="USA")
        Score.objects.create(participant=participant_z, event=self.event, turns_score=20.0, air_score=25.0, time_score=15.0)
        Score.objects.create(participant=participant_a, event=self.event, turns_score=20.0, air_score=25.0, time_score=15.0)
        response = self.client.get(reverse('scoring:event_ranking', args=[self.event.id]))
        ranked_scores = response.context['ranked_scores']
        self.assertEqual(ranked_scores[0]['participant'], participant_a)
        self.assertEqual(ranked_scores[1]['participant'], participant_z)

    def test_complete_tie_breaking_scenario(self):
        p1 = Participant.objects.create(first_name="A", last_name="Smith", nation="USA")
        p2 = Participant.objects.create(first_name="B", last_name="Jones", nation="CAN")
        p3 = Participant.objects.create(first_name="C", last_name="Williams", nation="GBR")
        p4 = Participant.objects.create(first_name="D", last_name="Brown", nation="FRA")
        p5 = Participant.objects.create(first_name="E", last_name="Davis", nation="AUS")
        Score.objects.create(participant=p1, event=self.event, turns_score=30.0, air_score=30.0, time_score=20.0)
        Score.objects.create(participant=p2, event=self.event, turns_score=25.0, air_score=30.0, time_score=20.0)
        Score.objects.create(participant=p3, event=self.event, turns_score=25.0, air_score=28.0, time_score=22.0)
        Score.objects.create(participant=p4, event=self.event, turns_score=25.0, air_score=25.0, time_score=20.0)
        Score.objects.create(participant=p5, event=self.event, turns_score=25.0, air_score=25.0, time_score=20.0)
        response = self.client.get(reverse('scoring:event_ranking', args=[self.event.id]))
        ranked_scores = response.context['ranked_scores']
        self.assertEqual(ranked_scores[0]['participant'], p1)
        self.assertEqual(ranked_scores[0]['position'], 1)
        self.assertEqual(ranked_scores[1]['participant'], p2)
        self.assertEqual(ranked_scores[1]['position'], 2)
        self.assertEqual(ranked_scores[2]['participant'], p3)
        self.assertEqual(ranked_scores[2]['position'], 3)
        self.assertEqual(ranked_scores[3]['participant'], p4)
        self.assertEqual(ranked_scores[3]['position'], 4)
        self.assertEqual(ranked_scores[4]['participant'], p5)
        self.assertEqual(ranked_scores[4]['position'], 5)

    def test_view_displays_correct_data(self):
        Score.objects.create(participant=self.participant1, event=self.event, turns_score=20.0, air_score=25.0, time_score=15.0)
        response = self.client.get(reverse('scoring:event_ranking', args=[self.event.id]))
        self.assertContains(response, self.event.name)
        self.assertContains(response, self.participant1.first_name)
        self.assertContains(response, self.participant1.last_name)
        self.assertContains(response, self.participant1.nation)
        self.assertContains(response, "20.00")
        self.assertContains(response, "25.00")
        self.assertContains(response, "15.00")
        self.assertContains(response, "60.00")

    def test_nonexistent_event(self):
        response = self.client.get(reverse('scoring:event_ranking', args=[99999]))
        self.assertEqual(response.status_code, 404)

    def test_positions_include_ordinals(self):
        Score.objects.create(participant=self.participant1, event=self.event, turns_score=20.0, air_score=25.0, time_score=15.0)
        Score.objects.create(participant=self.participant2, event=self.event, turns_score=25.0, air_score=30.0, time_score=20.0)
        response = self.client.get(reverse('scoring:event_ranking', args=[self.event.id]))
        ranked_scores = response.context['ranked_scores']
        self.assertEqual(ranked_scores[0]['label'], '1st')
        self.assertEqual(ranked_scores[1]['label'], '2nd')
