"""Admin registrations for the qa app."""

from django.contrib import admin

from .models import Answer, Question


class AnswerInline(admin.StackedInline):
    model = Answer
    extra = 0
    readonly_fields = ("created_at",)


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "short_text", "is_relevant", "created_at")
    list_filter = ("is_relevant", "created_at")
    search_fields = ("text", "user__username", "user__email")
    readonly_fields = ("question_hash", "created_at")
    inlines = [AnswerInline]

    @admin.display(description="Question")
    def short_text(self, obj):
        return obj.text[:80]


@admin.register(Answer)
class AnswerAdmin(admin.ModelAdmin):
    list_display = ("id", "question", "source", "created_at")
    list_filter = ("source", "created_at")
    search_fields = ("text", "question__text")
    readonly_fields = ("created_at",)
