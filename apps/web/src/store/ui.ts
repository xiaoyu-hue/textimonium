import { create } from 'zustand';

interface UiState {
  selectedUrn: string | null;
  activeRoute: string | null;
  setSelectedUrn: (urn: string | null) => void;
  setActiveRoute: (route: string | null) => void;
}

export const useUiStore = create<UiState>((set) => ({
  selectedUrn: null,
  activeRoute: null,
  setSelectedUrn: (urn) => set({ selectedUrn: urn }),
  setActiveRoute: (route) => set({ activeRoute: route }),
}));
