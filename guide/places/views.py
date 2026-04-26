from django.shortcuts import render, get_object_or_404
from django.db.models import Q
from .models import Place


# ──────────────────────────────────────────────────────────────────────────────
#  HOME VIEW
#  Renders the landing page with a handful of featured places.
# ──────────────────────────────────────────────────────────────────────────────

def home(request):
    # Show only published places; grab the 4 most recent for "Featured" section
    featured = Place.objects.filter(is_published=True).order_by('-created_at')[:4]
    context = {
        'featured_places': featured,
    }
    return render(request, 'places/home.html', context)


# ──────────────────────────────────────────────────────────────────────────────
#  PLACES LIST VIEW
#  Supports:
#    - Free-text search  (?q=banke)
#    - Category filter   (?category=temple)
#    - Combined          (?q=mandir&category=temple)
# ──────────────────────────────────────────────────────────────────────────────

def places_list(request):
    # Start with all published places
    places = Place.objects.filter(is_published=True)

    # --- Search ---
    # GET param ?q= searches across name, description, and history fields
    query = request.GET.get('q', '').strip()
    if query:
        places = places.filter(
            Q(name__icontains=query) |
            Q(description__icontains=query) |
            Q(history__icontains=query)
        )

    # --- Category filter ---
    # GET param ?category= filters by the category slug (e.g. 'temple', 'ghat')
    selected_category = request.GET.get('category', '').strip()
    if selected_category:
        places = places.filter(category=selected_category)

    # Build list of unique categories for the filter buttons in the template
    all_categories = Place.Category.choices   # e.g. [('temple','Temple'), ...]

    context = {
        'places':            places,
        'query':             query,
        'selected_category': selected_category,
        'all_categories':    all_categories,
        'result_count':      places.count(),
    }
    return render(request, 'places/places_list.html', context)