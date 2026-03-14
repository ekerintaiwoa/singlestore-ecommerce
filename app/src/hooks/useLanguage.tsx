import React, { createContext, useContext, useState, useEffect } from 'react';

export type SupportedLanguage = 'en' | 'de';

interface LanguageInfo {
    code: SupportedLanguage;
    name: string;
    flag: string;
}

export const SUPPORTED_LANGUAGES: LanguageInfo[] = [
    { code: 'en', name: 'English', flag: '🇬🇧' },
    { code: 'de', name: 'Deutsch', flag: '🇩🇪' },
];

interface LanguageContextType {
    currentLanguage: LanguageInfo;
    setLanguage: (code: SupportedLanguage) => void;
}

const LanguageContext = createContext<LanguageContextType | undefined>(undefined);

export const LanguageProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
    const [currentLanguage, setCurrentLanguage] = useState<LanguageInfo>(SUPPORTED_LANGUAGES[0]);

    // Read language off cookie or localStorage on mount
    useEffect(() => {
        try {
            const saved = localStorage.getItem('userLanguage');
            // Also potentially read the googtrans cookie to keep states in sync
            const cookies = document.cookie.split(';');
            let googTransLang = null;
            for (let c of cookies) {
                if (c.trim().startsWith('googtrans=')) {
                    googTransLang = c.split('=')[1].split('/')[2]; // e.g., /en/de -> de
                }
            }

            const activeLang = googTransLang || saved || 'en';
            const found = SUPPORTED_LANGUAGES.find(l => l.code === activeLang) || SUPPORTED_LANGUAGES[0];
            setCurrentLanguage(found);
        } catch (e) {
            console.error('Failed to load saved language:', e);
        }
    }, []);

    const setLanguage = (code: SupportedLanguage) => {
        const found = SUPPORTED_LANGUAGES.find(l => l.code === code);
        if (found) {
            setCurrentLanguage(found);
            localStorage.setItem('userLanguage', code);

            // Set the Google Translate cookie
            const domain = window.location.hostname;
            // Usually format is /auto/de but /en/de is safer if page language is en
            document.cookie = `googtrans=/en/${code}; path=/; domain=${domain}`;
            document.cookie = `googtrans=/en/${code}; path=/;`; // Also set for relative path

            // Reload page to force Google Translate widget to translate immediately
            window.location.reload();
        }
    };

    return (
        <LanguageContext.Provider value={{ currentLanguage, setLanguage }}>
            {children}
        </LanguageContext.Provider>
    );
};

export const useLanguageContext = () => {
    const context = useContext(LanguageContext);
    if (context === undefined) {
        throw new Error('useLanguageContext must be used within a LanguageProvider');
    }
    return context;
};
