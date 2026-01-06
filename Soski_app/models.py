from django.db import models
from django.contrib.auth.models import User
from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta

class Post(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def total_rating(self):
        # Сумма всех голосов за всё время
        return self.votes.aggregate(total=models.Sum('value'))['total'] or 0
    def get_rating(self):
        # Считаем сумму всех голосов (лайк +1, дизлайк -1)
        votes = Vote.objects.filter(post=self)
        return sum(v.value for v in votes)

class Vote(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='votes')
    value = models.IntegerField()
    # ВОТ ЭТО ПОЛЕ ДОЛЖНО БЫТЬ:
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'post')# Запрещает одному юзеру голосовать дважды за один пост