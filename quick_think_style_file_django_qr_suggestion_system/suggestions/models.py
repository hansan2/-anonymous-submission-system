from django.db import models
import uuid
from django.utils import timezone

class Suggestion(models.Model):
    CATEGORY_CHOICES = [
        ('general', '一般建议'),
        ('improvement', '改进建议'),
        ('complaint', '投诉'),
        ('praise', '表扬'),
        ('other', '其他'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    content = models.TextField(verbose_name='建议内容', max_length=1000)
    category = models.CharField(
        max_length=20, 
        choices=CATEGORY_CHOICES, 
        default='general',
        verbose_name='建议类型'
    )
    submitted_at = models.DateTimeField(default=timezone.now, verbose_name='提交时间')
    ip_address = models.GenericIPAddressField(null=True, blank=True, verbose_name='IP地址')
    user_agent = models.TextField(blank=True, verbose_name='用户代理')

    class Meta:
        verbose_name = '建议'
        verbose_name_plural = '建议列表'
        ordering = ['-submitted_at']

    def __str__(self):
        return f"{self.get_category_display()} - {self.submitted_at.strftime('%Y-%m-%d %H:%M')}" 