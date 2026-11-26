from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ('core', '0003_normalize_technical_business_writing'),
    ]

    operations = [
        migrations.SeparateDatabaseAndState(
            database_operations=[
                migrations.RunSQL(
                    sql='ALTER TABLE core_filesubmission ADD COLUMN IF NOT EXISTS sha256 varchar(64) NOT NULL DEFAULT \'\'',
                    reverse_sql='ALTER TABLE core_filesubmission DROP COLUMN IF EXISTS sha256',
                ),
            ],
            state_operations=[
                migrations.AddField(
                    model_name='filesubmission',
                    name='sha256',
                    field=models.CharField(blank=True, db_index=True, max_length=64),
                ),
            ],
        ),
    ]
