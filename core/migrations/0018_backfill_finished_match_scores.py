from django.db import migrations


def set_finished_scores_to_zero(apps, schema_editor):
    Match = apps.get_model('core', 'Match')
    FinalMatch = apps.get_model('core', 'FinalMatch')

    Match.objects.filter(status='finished', score_a__isnull=True).update(score_a=0)
    Match.objects.filter(status='finished', score_b__isnull=True).update(score_b=0)
    FinalMatch.objects.filter(status='finished', score_a__isnull=True).update(score_a=0)
    FinalMatch.objects.filter(status='finished', score_b__isnull=True).update(score_b=0)


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0017_alter_finalistteam_logo_alter_player_photo_and_more'),
    ]

    operations = [
        migrations.RunPython(set_finished_scores_to_zero, migrations.RunPython.noop),
    ]
