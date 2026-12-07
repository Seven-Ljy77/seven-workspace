import NoteListView from "../views/NoteViews/NoteListView.vue";
import NoteDetailView from "../views/NoteViews/NoteDetailView.vue";
import AdminNoteListView from "../views/NoteViews/AdminNoteListView.vue";
import AdminNoteEditView from "../views/NoteViews/AdminNoteEditView.vue";
import AdminNotePictureConfigView from "../views/NoteViews/AdminNotePictureConfigView.vue";
import AdminNoteCreateView from "../views/NoteViews/AdminNoteCreateView.vue";

const routes = [
    {
        path : "/notes",
        component : NoteListView
    },
    {
        path : "/notes/:id",
        component : NoteDetailView
    },
    {
        path : "/admin/notes",
        component : AdminNoteListView
    },
    {
        path : "/admin/notes/:id",
        component : AdminNoteEditView
    },
    {
        path : "/admin/notes/:id/picture",
        component : AdminNotePictureConfigView
    },
    {
        path : "/admin/notes/new",
        component : AdminNoteCreateView
    }
]

export default routes