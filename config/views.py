from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.http import require_POST

def home_view(request):
    """
    Landing / Homepage for the Multi-Vendor Fashion Hub
    """
    return render(request, 'home.html')

def about_view(request):
    """
    About Us page
    """
    return render(request, 'about.html')

def contact_view(request):
    """
    Contact Us page
    """
    return render(request, 'contact.html')

@require_POST
def set_intro_seen(request):
    """
    Session-based endpoint: marks intro animation as completed in session.
    Prevents replaying the intro on every navigation.
    """
    request.session['intro_shown'] = True
    return JsonResponse({'status': 'success', 'message': 'Intro animation marked as viewed in this session'})

def reset_intro(request):
    """
    Utility endpoint to reset intro session so testing/reviewing intro is easy.
    """
    if 'intro_shown' in request.session:
        del request.session['intro_shown']
    return JsonResponse({'status': 'success', 'message': 'Intro animation session reset'})
