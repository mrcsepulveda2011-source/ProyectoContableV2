from functools import wraps
from django.shortcuts import redirect, get_object_or_404
from empresas.models import Empresa

def get_empresa_activa(request):
    empresa_id = request.session.get('empresa_activa_id')
    if not empresa_id:
        return None
    return get_object_or_404(Empresa, id=empresa_id)

def empresa_activa_required(view_func):
    @wraps(view_func)
    def _wrapped(request, *args, **kwargs):
        if not request.session.get('empresa_activa_id'):
            return redirect('home')
        return view_func(request, *args, **kwargs)
    return _wrapped
