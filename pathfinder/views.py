import json

from django.conf import settings
from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.http import require_GET, require_POST
from django.views.decorators.csrf import ensure_csrf_cookie

from .algorithms import find_path, compare_algorithms
from .graph import serialize_nodes, serialize_edges

@ensure_csrf_cookie
def home(request):
    return render(request, "index.html", {
        "google_maps_api_key": settings.GOOGLE_MAPS_API_KEY,
    })

@require_GET
def nodes_api(request):
    return JsonResponse({"nodes": serialize_nodes(), "edges": serialize_edges()})

@require_POST
def find_path_api(request):
    try:
        payload = json.loads(request.body or "{}")
        source = payload.get("source")
        destination = payload.get("destination")
        algorithm = payload.get("algorithm", "dijkstra")
        if not source or not destination:
            return JsonResponse({"success": False, "error": "Source and destination are required."}, status=400)
        result = find_path(source, destination, algorithm)
        if not result["success"]:
            return JsonResponse({"success": False, "error": "No path exists between the selected nodes.", "result": result}, status=404)
        return JsonResponse({"success": True, "result": result})
    except json.JSONDecodeError:
        return JsonResponse({"success": False, "error": "Request body must contain valid JSON."}, status=400)
    except ValueError as exc:
        return JsonResponse({"success": False, "error": str(exc)}, status=400)

@require_POST
def compare_api(request):
    try:
        payload = json.loads(request.body or "{}")
        source = payload.get("source")
        destination = payload.get("destination")
        if not source or not destination:
            return JsonResponse({"success": False, "error": "Source and destination are required."}, status=400)
        results = compare_algorithms(source, destination)
        return JsonResponse({"success": True, "results": results})
    except json.JSONDecodeError:
        return JsonResponse({"success": False, "error": "Request body must contain valid JSON."}, status=400)
    except ValueError as exc:
        return JsonResponse({"success": False, "error": str(exc)}, status=400)
