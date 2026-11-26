from django.db import migrations


def normalize_subject(apps, schema_editor):
    Semester = apps.get_model('core', 'Semester')
    Subject = apps.get_model('core', 'Subject')

    semester = Semester.objects.filter(order=7).first()
    if not semester:
        return

    canonical = Subject.objects.filter(
        semester=semester,
        name='Technical & Business Writing',
    ).first()
    legacy = Subject.objects.filter(
        semester=semester,
        name='Technical & Business Writing (GE-461)',
    ).first()

    if canonical:
        canonical.code = 'GE-461'
        canonical.save(update_fields=['code'])
        if legacy:
            legacy.delete()
    elif legacy:
        legacy.name = 'Technical & Business Writing'
        legacy.code = 'GE-461'
        legacy.save(update_fields=['name', 'code'])


class Migration(migrations.Migration):
    dependencies = [('core', '0002_subject_code_and_catalog')]

    operations = [
        migrations.RunPython(normalize_subject, migrations.RunPython.noop),
    ]
