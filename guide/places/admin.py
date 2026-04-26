from django.contrib import admin
from django.utils.text import slugify
from django.utils.html import format_html
from .models import Place, Review, Comment, Suggestion


# ──────────────────────────────────────────────────────────────────────────────
#  INLINE: Reviews inside Place detail page
#  Admins can see + approve reviews directly while editing a Place.
# ──────────────────────────────────────────────────────────────────────────────

class ReviewInline(admin.TabularInline):
    model   = Review
    extra   = 0                          # don't show empty blank rows
    fields  = ('user', 'rating', 'comment', 'is_approved', 'created_at')
    readonly_fields = ('user', 'rating', 'comment', 'created_at')
    can_delete = True
    show_change_link = True              # link to full Review edit page


class CommentInline(admin.TabularInline):
    model   = Comment
    extra   = 0
    fields  = ('user', 'text', 'is_approved', 'created_at')
    readonly_fields = ('user', 'text', 'created_at')
    can_delete = True
    show_change_link = True


class SuggestionInline(admin.TabularInline):
    model   = Suggestion
    extra   = 0
    fields  = ('user', 'suggestion_type', 'text', 'is_resolved', 'created_at')
    readonly_fields = ('user', 'suggestion_type', 'text', 'created_at')
    can_delete = True
    show_change_link = True


# ──────────────────────────────────────────────────────────────────────────────
#  PLACE ADMIN
# ──────────────────────────────────────────────────────────────────────────────

@admin.register(Place)
class PlaceAdmin(admin.ModelAdmin):

    # ── List view columns ──────────────────────────────────────────────────────
    list_display = (
        'name', 'category', 'timings',
        'colored_status', 'avg_rating_display',
        'review_count_display', 'created_at',
    )

    # ── Sidebar filters ────────────────────────────────────────────────────────
    list_filter  = ('category', 'is_published', 'created_at')

    # ── Search box ─────────────────────────────────────────────────────────────
    search_fields = ('name', 'description', 'history')

    # ── Slug is auto-generated; make it editable but pre-populated ─────────────
    prepopulated_fields = {'slug': ('name',)}

    # ── Readonly timestamps ────────────────────────────────────────────────────
    readonly_fields = ('created_at', 'updated_at', 'avg_rating_display', 'review_count_display')

    # ── Inline sections ────────────────────────────────────────────────────────
    inlines = [ReviewInline, CommentInline, SuggestionInline]

    # ── Organised fieldsets for the edit form ─────────────────────────────────
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'slug', 'category', 'is_published', 'image')
        }),
        ('Description & History', {
            'fields': ('description', 'history'),
            'classes': ('wide',),
        }),
        ('Visitor Information', {
            'fields': ('timings', 'entry_rules', 'ticket_info'),
            'classes': ('wide',),
        }),
        ('Festivals & Guidelines', {
            'fields': ('festivals', 'dos_donts'),
            'classes': ('wide',),
        }),
        ('Location (for Maps)', {
            'fields': ('latitude', 'longitude'),
            'description': 'Enter decimal degree coordinates. '
                           'Find them on Google Maps → right-click → "What\'s here?"',
        }),
        ('Stats (read-only)', {
            'fields': ('avg_rating_display', 'review_count_display',
                       'created_at', 'updated_at'),
            'classes': ('collapse',),   # collapsed by default
        }),
    )

    # ── Bulk actions ───────────────────────────────────────────────────────────
    actions = ['publish_places', 'unpublish_places']

    @admin.action(description='✅ Publish selected places')
    def publish_places(self, request, queryset):
        updated = queryset.update(is_published=True)
        self.message_user(request, f'{updated} place(s) published.')

    @admin.action(description='🚫 Unpublish selected places')
    def unpublish_places(self, request, queryset):
        updated = queryset.update(is_published=False)
        self.message_user(request, f'{updated} place(s) unpublished.')

    # ── Custom display columns ─────────────────────────────────────────────────

    @admin.display(description='Status')
    def colored_status(self, obj):
        if obj.is_published:
            return format_html(
                '<span style="color:#2e7d32;font-weight:600;">● Published</span>'
            )
        return format_html(
            '<span style="color:#c62828;font-weight:600;">● Hidden</span>'
        )

    @admin.display(description='Avg Rating')
    def avg_rating_display(self, obj):
        avg = obj.average_rating()
        if avg is None:
            return '—'
        stars = '★' * int(avg) + '☆' * (5 - int(avg))
        return format_html(
            '<span style="color:#E87722;">{}</span> <span style="color:#888;">({}/5)</span>',
            stars, avg
        )

    @admin.display(description='Reviews')
    def review_count_display(self, obj):
        count = obj.review_count()
        return format_html('<b>{}</b>', count)

    # ── Auto-generate slug on save if blank ───────────────────────────────────
    def save_model(self, request, obj, form, change):
        if not obj.slug:
            obj.slug = slugify(obj.name)
        super().save_model(request, obj, form, change)


# ──────────────────────────────────────────────────────────────────────────────
#  REVIEW ADMIN
# ──────────────────────────────────────────────────────────────────────────────

@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):

    list_display  = (
        'user', 'place', 'star_display_col',
        'approval_badge', 'created_at'
    )
    list_filter   = ('is_approved', 'rating', 'created_at')
    search_fields = ('user__username', 'place__name', 'comment')
    readonly_fields = ('user', 'place', 'rating', 'comment', 'created_at')
    actions = ['approve_reviews', 'reject_reviews']

    @admin.action(description='✅ Approve selected reviews')
    def approve_reviews(self, request, queryset):
        updated = queryset.update(is_approved=True)
        self.message_user(request, f'{updated} review(s) approved.')

    @admin.action(description='🚫 Reject selected reviews')
    def reject_reviews(self, request, queryset):
        updated = queryset.update(is_approved=False)
        self.message_user(request, f'{updated} review(s) rejected.')

    @admin.display(description='Rating')
    def star_display_col(self, obj):
        filled = '★' * obj.rating
        empty  = '☆' * (5 - obj.rating)
        return format_html(
            '<span style="color:#E87722;font-size:1.1em;">{}</span>'
            '<span style="color:#ccc;font-size:1.1em;">{}</span>',
            filled, empty
        )

    @admin.display(description='Approved?')
    def approval_badge(self, obj):
        if obj.is_approved:
            return format_html(
                '<span style="background:#e8f5e9;color:#2e7d32;'
                'padding:2px 10px;border-radius:12px;font-size:0.82em;font-weight:600;">'
                '✓ Approved</span>'
            )
        return format_html(
            '<span style="background:#fff3e0;color:#e65100;'
            'padding:2px 10px;border-radius:12px;font-size:0.82em;font-weight:600;">'
            '⏳ Pending</span>'
        )

    # Allow toggling approval directly from the list with one click
    list_editable = ()  # kept empty intentionally — use bulk actions instead


# ──────────────────────────────────────────────────────────────────────────────
#  COMMENT ADMIN
# ──────────────────────────────────────────────────────────────────────────────

@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):

    list_display  = ('user', 'place', 'short_text', 'approval_badge', 'created_at')
    list_filter   = ('is_approved', 'created_at')
    search_fields = ('user__username', 'place__name', 'text')
    readonly_fields = ('user', 'place', 'text', 'created_at')
    actions = ['approve_comments', 'reject_comments']

    @admin.action(description='✅ Approve selected comments')
    def approve_comments(self, request, queryset):
        updated = queryset.update(is_approved=True)
        self.message_user(request, f'{updated} comment(s) approved.')

    @admin.action(description='🚫 Reject selected comments')
    def reject_comments(self, request, queryset):
        updated = queryset.update(is_approved=False)
        self.message_user(request, f'{updated} comment(s) rejected.')

    @admin.display(description='Comment preview')
    def short_text(self, obj):
        return obj.text[:80] + ('…' if len(obj.text) > 80 else '')

    @admin.display(description='Approved?')
    def approval_badge(self, obj):
        if obj.is_approved:
            return format_html(
                '<span style="background:#e8f5e9;color:#2e7d32;'
                'padding:2px 10px;border-radius:12px;font-size:0.82em;font-weight:600;">'
                '✓ Approved</span>'
            )
        return format_html(
            '<span style="background:#fff3e0;color:#e65100;'
            'padding:2px 10px;border-radius:12px;font-size:0.82em;font-weight:600;">'
            '⏳ Pending</span>'
        )


# ──────────────────────────────────────────────────────────────────────────────
#  SUGGESTION ADMIN
# ──────────────────────────────────────────────────────────────────────────────

@admin.register(Suggestion)
class SuggestionAdmin(admin.ModelAdmin):

    list_display  = (
        'user', 'place', 'suggestion_type',
        'short_text', 'resolved_badge', 'created_at'
    )
    list_filter   = ('suggestion_type', 'is_resolved', 'created_at')
    search_fields = ('user__username', 'place__name', 'text')
    readonly_fields = ('user', 'place', 'suggestion_type', 'text', 'created_at')
    actions = ['mark_resolved', 'mark_unresolved']

    @admin.action(description='✅ Mark selected as resolved')
    def mark_resolved(self, request, queryset):
        updated = queryset.update(is_resolved=True)
        self.message_user(request, f'{updated} suggestion(s) marked resolved.')

    @admin.action(description='🔄 Mark selected as unresolved')
    def mark_unresolved(self, request, queryset):
        updated = queryset.update(is_resolved=False)
        self.message_user(request, f'{updated} suggestion(s) marked unresolved.')

    @admin.display(description='Suggestion preview')
    def short_text(self, obj):
        return obj.text[:80] + ('…' if len(obj.text) > 80 else '')

    @admin.display(description='Status')
    def resolved_badge(self, obj):
        if obj.is_resolved:
            return format_html(
                '<span style="background:#e3f2fd;color:#1565c0;'
                'padding:2px 10px;border-radius:12px;font-size:0.82em;font-weight:600;">'
                '✓ Resolved</span>'
            )
        return format_html(
            '<span style="background:#fce4ec;color:#c62828;'
            'padding:2px 10px;border-radius:12px;font-size:0.82em;font-weight:600;">'
            '⏳ Pending</span>'
        )


# ──────────────────────────────────────────────────────────────────────────────
#  ADMIN SITE BRANDING
#  Customises the header shown in the Django admin panel.
# ──────────────────────────────────────────────────────────────────────────────

admin.site.site_header  = '🪷 Vrindavan Guide — Admin Panel'
admin.site.site_title   = 'Vrindavan Guide Admin'
admin.site.index_title  = 'Welcome, Admin. Manage places, reviews & suggestions.'