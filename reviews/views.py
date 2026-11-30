from django.shortcuts import redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.http import require_POST

from products.models import Product
from .models import Review
from .forms import ReviewForm

@login_required
@require_POST
def submit_review(request, product_id):
    product = get_object_or_404(Product, pk=product_id)
    form = ReviewForm(request.POST)

    if form.is_valid():
        review, created = Review.objects.update_or_create(
            product=product,
            user=request.user,
            defaults={
                'rating': form.cleaned_data['rating'],
                'title': form.cleaned_data.get('title', ''),
                'comment': form.cleaned_data['comment'],
                'is_approved': True
            }
        )
        if created:
            messages.success(request, "Thank you! Your customer review has been posted.")
        else:
            messages.info(request, "Your product review has been updated.")
    else:
        messages.error(request, "Please provide a valid rating and review comment.")

    return redirect('products:detail', pk=product.pk)
