from django.contrib import admin
from .models import Feedback

@admin.register(Feedback)
class FeedbackAdmin(admin.ModelAdmin):
    list_display = ('subject', 'email', 'created_at', 'is_resolved')
    search_fields = ('email', 'subject')
    list_filter = ('is_resolved',)
