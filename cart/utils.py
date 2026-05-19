"""Cart helper utilities."""

from django.shortcuts import redirect
from django.utils.http import url_has_allowed_host_and_scheme


def safe_redirect(request, default_url_name='cart'):
    """
    Redirect to ?next= URL only if it is safe (same host).
    Falls back to a named URL (e.g. 'cart').
    """
    next_url = (request.POST.get('next') or request.GET.get('next') or '').strip()
    if next_url and url_has_allowed_host_and_scheme(
        url=next_url,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    ):
        return redirect(next_url)
    return redirect(default_url_name)
