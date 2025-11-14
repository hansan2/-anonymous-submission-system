from django.contrib import admin
from .models import Suggestion

@admin.register(Suggestion)
class SuggestionAdmin(admin.ModelAdmin):
    list_display = ['category', 'content_preview', 'submitted_at', 'ip_address']
    list_filter = ['category', 'submitted_at']
    search_fields = ['content']
    readonly_fields = ['submitted_at', 'ip_address', 'user_agent']

    def content_preview(self, obj):
        return obj.content[:50] + '...' if len(obj.content) > 50 else obj.content
    content_preview.short_description = '内容预览' 