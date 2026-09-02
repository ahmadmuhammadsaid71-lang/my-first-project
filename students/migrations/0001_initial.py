from django.db import migrations, models

class Migration(migrations.Migration):
    initial = True
    dependencies = []
    operations = [migrations.CreateModel(name='Student', fields=[('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')), ('matric_no', models.CharField(max_length=30, unique=True)), ('full_name', models.CharField(max_length=200)), ('department', models.CharField(max_length=150)), ('level', models.CharField(max_length=30))], options={'ordering':['full_name'], 'indexes':[models.Index(fields=['matric_no'], name='students_stu_matric__6a3d5b_idx'), models.Index(fields=['department'], name='students_stu_departm_ae0f3a_idx')]} )]
