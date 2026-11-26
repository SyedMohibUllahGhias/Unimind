from django.db import migrations


def create_agent_trace_table_if_missing(apps, schema_editor):
    AgentTrace = apps.get_model('core', 'AgentTrace')
    existing_tables = set(schema_editor.connection.introspection.table_names())
    if AgentTrace._meta.db_table not in existing_tables:
        schema_editor.create_model(AgentTrace)


class Migration(migrations.Migration):
    dependencies = [
        ('core', '0004_add_submission_sha256'),
    ]

    operations = [
        migrations.SeparateDatabaseAndState(
            database_operations=[
                migrations.RunPython(
                    create_agent_trace_table_if_missing,
                    migrations.RunPython.noop,
                ),
            ],
            state_operations=[],
        ),
    ]
