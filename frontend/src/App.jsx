import { useState, useEffect, useCallback } from 'react'
import axios from 'axios'

// Vehicle Makes for Dropdown
const VEHICLE_MAKES = [
    "Toyota", "Honda", "Ford", "Chevrolet", "BMW",
    "Mercedes-Benz", "Tesla", "Hyundai", "Kia", "Subaru"
];

// Simple custom debounce hook
function useDebounce(value, delay) {
    const [debouncedValue, setDebouncedValue] = useState(value);
    useEffect(() => {
        const handler = setTimeout(() => {
            setDebouncedValue(value);
        }, delay);
        return () => {
            clearTimeout(handler);
        };
    }, [value, delay]);
    return debouncedValue;
}

function App() {
    const [role, setRole] = useState('Seller')
    const [userId, setUserId] = useState('1')

    // Search Inputs
    const [query, setQuery] = useState('')
    const [make, setMake] = useState('')
    const [year, setYear] = useState('')

    // Results & Pagination
    const [results, setResults] = useState([])
    const [loading, setLoading] = useState(false)
    const [error, setError] = useState(null)
    const [skip, setSkip] = useState(0)
    const [limit] = useState(20) // Page size
    const [hasMore, setHasMore] = useState(false)

    // Debounce the text query
    const debouncedQuery = useDebounce(query, 300)

    // Reset pagination when filters change
    useEffect(() => {
        setSkip(0);
        setResults([]);
    }, [debouncedQuery, role, userId, make, year]);

    const performSearch = useCallback(async (isLoadMore = false) => {
        setLoading(true)
        setError(null)

        try {
            const params = {
                q: debouncedQuery,
                user_role: role,
                user_id: userId,
                skip: isLoadMore ? skip : 0,
                limit: limit
            }

            if (make) params.make = make;
            if (year) params.year = year;

            const response = await axios.get('http://localhost:8004/search', { params })
            const newHits = response.data.hits || [];

            if (isLoadMore) {
                setResults(prev => [...prev, ...newHits]);
            } else {
                setResults(newHits);
            }

            // Check if we have more results to load
            setHasMore(newHits.length === limit);

        } catch (err) {
            console.error(err)
            setError('Connection to Search Service failed. Please ensure Docker is running.')
        } finally {
            setLoading(false)
        }
    }, [debouncedQuery, role, userId, make, year, skip, limit])

    // Initial Search & Filter Changes
    useEffect(() => {
        // Only search if we are at skip 0 (initial load/reset)
        if (skip === 0) {
            performSearch(false);
        }
    }, [skip, performSearch]);

    const handleLoadMore = () => {
        setSkip(prev => prev + limit);
        // specific useEffect will trigger performSearch(true) ? No, useEffect depends on skip, 
        // but we need to know if it's a load more.
        // Actually, better to explicitly call search here or have useEffect handle it.
        // Let's rely on the useEffect dependency on 'skip' BUT we need to distinguish reset vs load more.
        // A cleaner way:
    };

    // Better approach to avoid double calls:
    // Remove the useEffect[skip] and logic above.
    // 1. useEffect[filters] -> resets skip to 0, calls search(false)
    // 2. handleLoadMore -> increments skip, calls search(true)
    // But state updates are async.

    // Let's refactor slightly for stability:
    const search = async (offset, append) => {
        setLoading(true);
        setError(null);
        if (!userId) {
            setError('Please enter a valid Account ID.');
            setLoading(false);
            return;
        }

        try {
            const params = {
                q: debouncedQuery,
                user_role: role,
                user_id: userId,
                skip: offset,
                limit: limit
            }
            if (make) params.make = make;
            if (year) params.year = year;

            const response = await axios.get('http://localhost:8004/search', { params })
            const newHits = response.data.hits || [];

            if (append) {
                setResults(prev => [...prev, ...newHits]);
            } else {
                setResults(newHits);
            }
            setHasMore(newHits.length === limit);
        } catch (err) {
            setError(err.message);
        } finally {
            setLoading(false);
        }
    }

    // Trigger search on filter change
    useEffect(() => {
        setSkip(0);
        search(0, false);
    }, [debouncedQuery, role, userId, make, year]);

    const onLoadMore = () => {
        const newSkip = skip + limit;
        setSkip(newSkip);
        search(newSkip, true);
    }

    const handleFormSubmit = (e) => {
        e.preventDefault()
    }

    const getStatusColor = (status) => {
        switch (status?.toLowerCase()) {
            case 'active': case 'completed': case 'delivered': return 'green';
            case 'sold': return 'blue';
            case 'scheduled': return 'orange';
            case 'cancelled': return 'red';
            default: return 'gray';
        }
    }

    const formatCurrency = (amount) => {
        return new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD' }).format(amount)
    }

    const formatDate = (dateStr) => {
        if (!dateStr) return 'N/A'
        return new Date(dateStr).toLocaleDateString()
    }

    return (
        <div className="app-container">
            <header className="app-header">
                <h1 className="app-title">Centralized Search Portal</h1>
                <div className="app-subtitle">Unified search across Offers, Purchases, and Transports</div>
            </header>

            <div className="search-panel">
                <form onSubmit={handleFormSubmit} className="search-form">
                    <div className="form-group col-role">
                        <label>User Role</label>
                        <select
                            value={role}
                            onChange={(e) => setRole(e.target.value)}
                            className="input-control"
                        >
                            <option value="Seller">Seller</option>
                            <option value="Buyer">Buyer</option>
                            <option value="Carrier">Carrier</option>
                            <option value="Agent">Agent</option>
                        </select>
                    </div>

                    <div className="form-group col-id">
                        <label>Account ID</label>
                        <input
                            type="number"
                            value={userId}
                            onChange={(e) => setUserId(e.target.value)}
                            placeholder="ID"
                            className="input-control"
                            min="1"
                        />
                    </div>

                    <div className="form-group" style={{ gridColumn: 'span 2' }}>
                        <label>Make</label>
                        <select
                            value={make}
                            onChange={(e) => setMake(e.target.value)}
                            className="input-control"
                        >
                            <option value="">All Makes</option>
                            {VEHICLE_MAKES.map(m => (
                                <option key={m} value={m}>{m}</option>
                            ))}
                        </select>
                    </div>

                    <div className="form-group" style={{ gridColumn: 'span 2' }}>
                        <label>Year</label>
                        <input
                            type="number"
                            value={year}
                            onChange={(e) => setYear(e.target.value)}
                            placeholder="Year"
                            className="input-control"
                            min="1990"
                            max="2026"
                        />
                    </div>

                    <div className="form-group col-query" style={{ gridColumn: 'span 3' }}>
                        <label>Search Model / VIN</label>
                        <input
                            type="text"
                            value={query}
                            onChange={(e) => setQuery(e.target.value)}
                            placeholder="Type to search..."
                            className="input-control"
                            autoFocus
                        />
                    </div>
                </form>
            </div>

            <div className="results-area">
                {error && (
                    <div style={{
                        backgroundColor: '#fee2e2',
                        color: '#ef4444',
                        padding: '1rem',
                        borderRadius: '8px',
                        marginBottom: '2rem',
                        border: '1px solid #fecaca'
                    }}>
                        {error}
                    </div>
                )}

                {loading && results.length === 0 && (
                    <div className="results-grid">
                        {[1, 2, 3, 4].map(i => (
                            <div key={i} className="skeleton-card">
                                <div className="skeleton" style={{ width: '30%', height: '24px', marginBottom: '1rem' }}></div>
                                <div className="skeleton" style={{ width: '60%', height: '32px', marginBottom: '1rem' }}></div>
                                <div className="skeleton" style={{ width: '100%', height: '16px', marginBottom: '0.5rem' }}></div>
                                <div className="skeleton" style={{ width: '80%', height: '16px', marginBottom: '0.5rem' }}></div>
                            </div>
                        ))}
                    </div>
                )}

                {!loading && results.length > 0 && (
                    <div className="results-header">
                        <h3 style={{ margin: 0, fontSize: '1.5rem' }}>
                            Results
                        </h3>
                    </div>
                )}

                <div className="results-grid">
                    {results.map((item, index) => (
                        <div key={index} className="result-card" style={{ animationDelay: `${(index % 20) * 30}ms` }}>
                            <div className="card-header">
                                <span className={`badge badge-${item.doc_type}`}>
                                    {item.doc_type}
                                </span>
                                <span className="card-id">#{item.id}</span>
                            </div>

                            <div className="card-content">
                                {/* Common Vehicle Header (if enriched) */}
                                {(item.make || item.model) && (
                                    <div style={{ marginBottom: '0.5rem', borderBottom: '1px solid #f1f5f9', paddingBottom: '0.5rem' }}>
                                        <div style={{ fontWeight: '800', fontSize: '1.1rem' }}>{item.year} {item.make} {item.model}</div>
                                        <div style={{ fontFamily: 'monospace', color: 'var(--text-secondary)', fontSize: '0.85rem' }}>{item.vin}</div>
                                    </div>
                                )}

                                {/* OFFER CARD */}
                                {item.doc_type === 'offer' && (
                                    <div className="card-meta">
                                        {!item.make && <h4 className="card-title">{item.year} {item.make} {item.model}</h4>}
                                        <div className="meta-row">
                                            <span>Price</span>
                                            <span style={{ fontWeight: 'bold', color: 'var(--text-primary)' }}>{formatCurrency(item.price)}</span>
                                        </div>
                                        <div className="meta-row">
                                            <span>Location</span>
                                            <span>{item.location}</span>
                                        </div>
                                        <div className="meta-row">
                                            <span>Status</span>
                                            <span className="status-indicator" style={{ color: getStatusColor(item.status) }}>
                                                <span className="status-dot"></span> {item.status}
                                            </span>
                                        </div>
                                    </div>
                                )}

                                {/* PURCHASE CARD */}
                                {item.doc_type === 'purchase' && (
                                    <div className="card-meta">
                                        {!item.make && <h4 className="card-title">Purchase #{item.id}</h4>}
                                        <div className="meta-row">
                                            <span>Amount</span>
                                            <span style={{ fontWeight: 'bold' }}>{formatCurrency(item.amount)}</span>
                                        </div>
                                        <div className="meta-row">
                                            <span>Buyer ID</span>
                                            <span>{item.buyer_id}</span>
                                        </div>
                                        <div className="meta-row">
                                            <span>Status</span>
                                            <span className="status-indicator" style={{ color: getStatusColor(item.status) }}>
                                                <span className="status-dot"></span> {item.status}
                                            </span>
                                        </div>
                                    </div>
                                )}

                                {/* TRANSPORT CARD */}
                                {item.doc_type === 'transport' && (
                                    <div className="card-meta">
                                        {!item.make && <h4 className="card-title">Transport #{item.id}</h4>}
                                        <div className="meta-row">
                                            <span>Route</span>
                                            <span style={{ textAlign: 'right', fontSize: '0.9em' }}>{item.pickup_location || item.origin} ➝ {item.delivery_location || item.destination}</span>
                                        </div>
                                        <div className="meta-row">
                                            <span>Scheduled</span>
                                            <span>{formatDate(item.schedule_date)}</span>
                                        </div>
                                        <div className="meta-row">
                                            <span>Status</span>
                                            <span className="status-indicator" style={{ color: getStatusColor(item.status) }}>
                                                <span className="status-dot"></span> {item.status}
                                            </span>
                                        </div>
                                    </div>
                                )}
                            </div>
                        </div>
                    ))}
                </div>

                {loading && results.length > 0 && (
                    <div style={{ textAlign: 'center', padding: '2rem', color: 'var(--text-secondary)' }}>
                        <span style={{ fontSize: '1.5rem' }}>⏳</span> Loading more...
                    </div>
                )}

                {hasMore && !loading && (
                    <div className="load-more-container">
                        <button className="btn-secondary" onClick={onLoadMore}>
                            Load More Results
                        </button>
                    </div>
                )}

                {!loading && results.length === 0 && !error && (
                    <div className="empty-state">
                        <div style={{ fontSize: '3rem', marginBottom: '1rem' }}>🔍</div>
                        <h3>No results found</h3>
                        <p>Try adjusting your filters or search query.</p>
                    </div>
                )}
            </div>
        </div>
    )
}

export default App
