import NoteListView from "../views/NoteViews/NoteListView.vue";
import NoteDetailView from "../views/NoteViews/NoteDetailView.vue";
import AdminNoteListView from "../views/NoteViews/AdminNoteListView.vue";
import AdminNoteEditView from "../views/NoteViews/AdminNoteEditView.vue";
import AdminNotePictureConfigView from "../views/NoteViews/AdminNotePictureConfigView.vue";
import AdminNoteCreateView from "../views/NoteViews/AdminNoteCreateView.vue";

const routes = [
    {
        path : "/notes",
        component : NoteListView,
        meta : { title : "笔记" }
    },
    {
        path : "/notes/:id",
        component : NoteDetailView,
        meta : { title : "笔记" }
    },
    {
        path : "/admin/notes",
        component : AdminNoteListView,
        meta : { title : "笔记管理" }
    },
    {
        path : "/admin/notes/:id",
        component : AdminNoteEditView,
        meta : { title : "编辑笔记" }
    },
    {
        path : "/admin/notes/:id/picture",
        component : AdminNotePictureConfigView,
        meta : { title : "笔记图片" }
    },
    {
        path : "/admin/notes/new",
        component : AdminNoteCreateView,
        meta : { title : "新建笔记" }
    }
]

export default routes