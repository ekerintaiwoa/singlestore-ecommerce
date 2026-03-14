import React, { createContext, useContext, useState, useEffect } from 'react';

interface LocationInfo {
    lat: number;
    lng: number;
    label: string; // e.g. "Altona" or "Your Location"
}

interface LocationContextType {
    userLocation: LocationInfo | null;
    locationError: string;
    isLocating: boolean;
    detectLocation: () => void;
    setManualLocation: (lat: number, lng: number, label: string) => void;
    clearLocation: () => void;
}

const LocationContext = createContext<LocationContextType | undefined>(undefined);

export const LocationProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
    const [userLocation, setUserLocation] = useState<LocationInfo | null>(null);
    const [locationError, setLocationError] = useState('');
    const [isLocating, setIsLocating] = useState(false);

    // Try to load saved location on mount
    useEffect(() => {
        try {
            const saved = localStorage.getItem('userLocation');
            if (saved) {
                setUserLocation(JSON.parse(saved));
            }
        } catch (e) {
            console.error('Failed to load saved location:', e);
        }
    }, []);

    // Save location when it changes
    useEffect(() => {
        if (userLocation) {
            localStorage.setItem('userLocation', JSON.stringify(userLocation));
        } else {
            localStorage.removeItem('userLocation');
        }
    }, [userLocation]);

    const detectLocation = () => {
        if (!navigator.geolocation) {
            setLocationError('Geolocation is not supported by your browser');
            return;
        }

        setIsLocating(true);
        setLocationError('');

        navigator.geolocation.getCurrentPosition(
            async (position) => {
                const lat = position.coords.latitude;
                const lng = position.coords.longitude;

                // Reverse Geocoding to get the area name (using simple Nominatim API mapping or generic fallback)
                try {
                    const response = await fetch(`https://nominatim.openstreetmap.org/reverse?format=json&lat=${lat}&lon=${lng}&zoom=14`);
                    const data = await response.json();
                    const areaName = data.address?.suburb || data.address?.city_district || data.address?.city || data.address?.town || 'Detected Location';

                    setUserLocation({ lat, lng, label: areaName });
                } catch (error) {
                    console.error('Reverse geocoding failed:', error);
                    setUserLocation({ lat, lng, label: 'Detected Location' });
                } finally {
                    setIsLocating(false);
                }
            },
            (error) => {
                setIsLocating(false);
                setLocationError('Unable to retrieve your location');
                console.error("Error getting location:", error);
            }
        );
    };

    const setManualLocation = (lat: number, lng: number, label: string) => {
        setUserLocation({ lat, lng, label });
    };

    const clearLocation = () => {
        setUserLocation(null);
    };

    return (
        <LocationContext.Provider value={{
            userLocation,
            locationError,
            isLocating,
            detectLocation,
            setManualLocation,
            clearLocation
        }}>
            {children}
        </LocationContext.Provider>
    );
};

export const useLocationContext = () => {
    const context = useContext(LocationContext);
    if (context === undefined) {
        throw new Error('useLocationContext must be used within a LocationProvider');
    }
    return context;
};
