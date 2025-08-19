from django.db import models
from demo_app.model.users import User

class Task(models.Model):
    title = models.CharField(max_length=20, blank=True, null=True)
    description = models.CharField(max_length=255, blank=True, null=True)
    STATUS_CHOICES = [(1, 'pending'), (2, 'In Progress'), (3, 'Completed')]   
    status = models.PositiveSmallIntegerField(choices=STATUS_CHOICES, default=1)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='task_user')

    def __str__(self):
        return self.title
    
    class Meta:
        db_table = 'task'
    

