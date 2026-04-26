from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator


# ──────────────────────────────────────────────────────────────────────────────
#  PLACE MODEL
# ──────────────────────────────────────────────────────────────────────────────

class Place(models.Model):

    class Category(models.TextChoices):
        TEMPLE       = 'temple',       'Temple'
        TOURIST_SPOT = 'tourist_spot', 'Tourist Spot'
        GHAT         = 'ghat',         'Ghat'
        ASHRAM       = 'ashram',       'Ashram'
        MARKET       = 'market',       'Market'

    name         = models.CharField(max_length=200)
    slug         = models.SlugField(max_length=220, unique=True,
                     help_text="URL-friendly name. Auto-filled by admin.")
    category     = models.CharField(max_length=20, choices=Category.choices,
                     default=Category.TEMPLE)
    description  = models.TextField(
                     help_text="Short overview shown on the listing card.")
    history      = models.TextField(blank=True,
                     help_text="Historical background — shown in expandable section.")
    timings      = models.CharField(max_length=300, blank=True,
                     help_text="e.g. 8 AM – 12 PM, 4 PM – 9 PM")
    entry_rules  = models.TextField(blank=True,
                     help_text="Dress code, footwear, photography rules, etc.")
    ticket_info  = models.TextField(blank=True,
                     help_text="Free / ticket price / VIP darshan details.")
    festivals    = models.TextField(blank=True,
                     help_text="Major festivals celebrated here.")
    dos_donts    = models.TextField(blank=True,
                     help_text="Visitor do's and don'ts.")
    latitude     = models.DecimalField(max_digits=9, decimal_places=6,
                     null=True, blank=True, help_text="e.g. 27.573800")
    longitude    = models.DecimalField(max_digits=9, decimal_places=6,
                     null=True, blank=True, help_text="e.g. 77.696100")
    image        = models.ImageField(upload_to='places/', null=True, blank=True,
                     help_text="Cover photo for the detail page.")
    is_published = models.BooleanField(default=True,
                     help_text="Uncheck to hide this place without deleting it.")
    created_at   = models.DateTimeField(auto_now_add=True)
    updated_at   = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']
        verbose_name = 'Place'
        verbose_name_plural = 'Places'

    def __str__(self):
        return f"{self.name} ({self.get_category_display()})"

    def average_rating(self):
        approved = self.reviews.filter(is_approved=True)
        if not approved.exists():
            return None
        return round(sum(r.rating for r in approved) / approved.count(), 1)

    def review_count(self):
        return self.reviews.filter(is_approved=True).count()


# ──────────────────────────────────────────────────────────────────────────────
#  REVIEW MODEL
# ──────────────────────────────────────────────────────────────────────────────

class Review(models.Model):

    user        = models.ForeignKey(User, on_delete=models.CASCADE,
                    related_name='reviews')
    place       = models.ForeignKey(Place, on_delete=models.CASCADE,
                    related_name='reviews')
    rating      = models.PositiveSmallIntegerField(
                    validators=[MinValueValidator(1), MaxValueValidator(5)],
                    help_text="1 (poor) to 5 (excellent)")
    comment     = models.TextField()
    is_approved = models.BooleanField(default=False,
                    help_text="Tick to publish this review.")
    created_at  = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'place')   # one review per user per place
        ordering = ['-created_at']
        verbose_name = 'Review'
        verbose_name_plural = 'Reviews'

    def __str__(self):
        return f"{self.user.username} → {self.place.name} ({self.rating}★)"

    def star_display(self):
        return '★' * self.rating + '☆' * (5 - self.rating)


# ──────────────────────────────────────────────────────────────────────────────
#  COMMENT MODEL
# ──────────────────────────────────────────────────────────────────────────────

class Comment(models.Model):

    user        = models.ForeignKey(User, on_delete=models.CASCADE,
                    related_name='comments')
    place       = models.ForeignKey(Place, on_delete=models.CASCADE,
                    related_name='comments')
    text        = models.TextField()
    is_approved = models.BooleanField(default=False,
                    help_text="Tick to publish this comment.")
    created_at  = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Comment'
        verbose_name_plural = 'Comments'

    def __str__(self):
        preview = self.text[:60] + ('…' if len(self.text) > 60 else '')
        return f"{self.user.username} on {self.place.name}: {preview}"


# ──────────────────────────────────────────────────────────────────────────────
#  SUGGESTION MODEL
# ──────────────────────────────────────────────────────────────────────────────

class Suggestion(models.Model):

    class SuggestionType(models.TextChoices):
        CORRECTION = 'correction', 'Correction (wrong info)'
        ADDITION   = 'addition',   'Missing info to add'
        TIMING     = 'timing',     'Timing update'
        OTHER      = 'other',      'Other'

    user            = models.ForeignKey(User, on_delete=models.CASCADE,
                        related_name='suggestions')
    place           = models.ForeignKey(Place, on_delete=models.CASCADE,
                        related_name='suggestions')
    suggestion_type = models.CharField(max_length=20,
                        choices=SuggestionType.choices,
                        default=SuggestionType.OTHER)
    text            = models.TextField()
    is_resolved     = models.BooleanField(default=False,
                        help_text="Mark resolved once the change is applied.")
    created_at      = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Suggestion'
        verbose_name_plural = 'Suggestions'

    def __str__(self):
        return (f"{self.get_suggestion_type_display()} by "
                f"{self.user.username} for {self.place.name}")