from django.db import migrations, models

class Migration(migrations.Migration):
    dependencies = [('core', '0005_repair_missing_agenttrace_table')]
    operations = [
        migrations.AddField(model_name='filesubmission',name='publish_status',field=models.CharField(choices=[('not_published','Not published'),('queued','Queued'),('publishing','Publishing'),('published','Published'),('failed','Failed')],default='not_published',max_length=20)),
        migrations.AddField(model_name='filesubmission',name='publish_error',field=models.TextField(blank=True)),
        migrations.AddField(model_name='filesubmission',name='published_at',field=models.DateTimeField(blank=True,null=True)),
        migrations.AddField(model_name='filesubmission',name='drive_file_id',field=models.CharField(blank=True,max_length=255)),
        migrations.AddField(model_name='filesubmission',name='publish_timings',field=models.JSONField(blank=True,default=dict)),
        migrations.AddField(model_name='filesubmission',name='publish_attempts',field=models.PositiveIntegerField(default=0)),
        migrations.AddField(model_name='filesubmission',name='publish_queued_at',field=models.DateTimeField(blank=True,null=True)),
    ]
