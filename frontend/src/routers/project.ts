import ProjectListView from "../views/ProjectViews/ProjectListView.vue";
import ProjectDetailView from "../views/ProjectViews/ProjectDetailView.vue";
import AdminProjectListView from "../views/ProjectViews/AdminProjectListView.vue";
import AdminProjectCreateView from "../views/ProjectViews/AdminProjectCreateView.vue";
import AdminProjectEditView from "../views/ProjectViews/AdminProjectEditView.vue";
import TechTagManageView from "../views/ProjectViews/TechTagManageView.vue";

const routes = [
    {
        path : "/projects",
        component : ProjectListView,
        meta : { title : "项目" }
    },
    {
        path : "/projects/:id" ,
        component : ProjectDetailView,
        meta : { title : "项目" }
    },
    {
        path : "/admin/projects",
        component : AdminProjectListView,
        meta : { title : "项目管理" }
    },
    {
        path : "/admin/projects/new",
        component : AdminProjectCreateView,
        meta : { title : "新建项目" }
    },
    {
        path : "/admin/projects/:id",
        component : AdminProjectEditView,
        meta : { title : "编辑项目" }
    },
    {
        path : "/admin/techtags",
        component : TechTagManageView,
        meta : { title : "标签管理" }
    },
]

export default routes