from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0018_backfill_finished_match_scores'),
    ]

    operations = [
        migrations.AddField(
            model_name='finalmatch',
            name='round',
            field=models.CharField(choices=[('playoff', 'Match de barrage'), ('round_of_16', 'Huitieme de finale'), ('quarter_final', 'Quart de finale'), ('semi_final', 'Demi-finale'), ('third_place', 'Match pour la 3e place'), ('final', 'Finale')], default='quarter_final', max_length=30),
        ),
    ]
