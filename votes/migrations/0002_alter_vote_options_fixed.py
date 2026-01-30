# Generated migration for unique voting constraint with duplicate cleanup

from django.db import migrations


def remove_duplicate_votes(apps, schema_editor):
    """Удаляет дублирующиеся голоса, оставляя только первый"""
    Vote = apps.get_model('votes', 'Vote')
    
    # Получаем все комбинации voting_id и user_id
    votes = Vote.objects.all().order_by('voting_id', 'user_id', 'voted_at')
    
    seen = set()
    to_delete = []
    
    for vote in votes:
        key = (vote.voting_id, vote.user_id)
        if key in seen:
            # Это дубликат - помечаем на удаление
            to_delete.append(vote.id)
        else:
            # Первое вхождение - запоминаем
            seen.add(key)
    
    # Удаляем дубликаты
    if to_delete:
        Vote.objects.filter(id__in=to_delete).delete()
        print(f"Удалено {len(to_delete)} дублирующихся голосов")


class Migration(migrations.Migration):

    dependencies = [
        ('votes', '0001_initial'),
    ]

    operations = [
        # Сначала удаляем дубликаты
        migrations.RunPython(remove_duplicate_votes, migrations.RunPython.noop),
        
        # Затем добавляем unique constraint
        migrations.AlterUniqueTogether(
            name='vote',
            unique_together={('voting', 'user')},
        ),
    ]
