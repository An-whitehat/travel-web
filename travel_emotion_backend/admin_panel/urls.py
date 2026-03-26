from django.urls import path
from . import views

urlpatterns = [
    path("add-dia-diem/",    views.add_dia_diem,      name="add_dia_diem"),
    path("add-hoat-dong/",   views.add_hoat_dong,     name="add_hoat_dong"),
    path("add-cam-xuc/",     views.add_cam_xuc,       name="add_cam_xuc"),
    path("add-relationship/",views.add_relationship,  name="add_relationship"),
    path("graph-summary/",   views.get_graph_summary, name="graph_summary"),
]