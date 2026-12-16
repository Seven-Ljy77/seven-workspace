import EssayListView from "../views/EssayViews/EssayListView.vue";
import EssayDetailView from "../views/EssayViews/EssayDetailView.vue";
import AdminEssayListView from "../views/EssayViews/AdminEssayListView.vue";
import AdminEssayEditView from "../views/EssayViews/AdminEssayEditView.vue";
import AdminEssayPictureConfigView from "../views/EssayViews/AdminEssayPictureConfigView.vue";
import AdminEssayCreateView from "../views/EssayViews/AdminEssayCreateView.vue";

const routes = [
    {
        path : "/essays",
        component : EssayListView,
        meta : { title : "杂谈" }
    },
    {
        path : "/essays/:id",
        component : EssayDetailView,
        meta : { title : "杂谈" }
    },
    {
        path : "/admin/essays",
        component : AdminEssayListView,
        meta : { title : "杂谈管理" }
    },
    {
        path : "/admin/essays/:id",
        component : AdminEssayEditView,
        meta : { title : "编辑杂谈" }
    },
    {
        path : "/admin/essays/:id/picture",
        component : AdminEssayPictureConfigView,
        meta : { title : "杂谈图片" }
    },
    {
        path : "/admin/essays/new",
        component : AdminEssayCreateView,
        meta : { title : "新建杂谈" }
    }
]

export default routes
