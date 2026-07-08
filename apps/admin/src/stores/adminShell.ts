import { defineStore } from 'pinia';

export type AdminPage = 'dashboard' | 'levels' | 'config' | 'risk';

export const useAdminShellStore = defineStore('adminShell', {
  state: () => ({
    activePage: 'levels' as AdminPage,
    adminUser: 'local_admin',
    loading: false,
    lastError: null as string | null,
  }),
  actions: {
    open(page: AdminPage) {
      this.activePage = page;
    },
    setError(error: string | null) {
      this.lastError = error;
    },
  },
});
