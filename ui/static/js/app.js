// Tabaani Experience Swipe App with Personalized Recommendations
class TabaaniApp {
    constructor() {
        this.experiences = [];
        this.currentIndex = 0;
        this.isLoading = false;
        this.userId = null;
        this.totalSwipes = 0;
        this.init();
    }

    async init() {
        this.bindEvents();
        await this.loadExperiences();
        this.renderCurrentCard();
    }

    bindEvents() {
        // Button events
        document.getElementById('likeBtn').addEventListener('click', () => this.handleLike());
        document.getElementById('skipBtn').addEventListener('click', () => this.handleSkip());
        document.getElementById('infoBtn').addEventListener('click', () => this.handleInfo());

        // Touch/Mouse events for swiping
        this.bindSwipeEvents();
    }

    bindSwipeEvents() {
        const container = document.getElementById('cardsContainer');
        let startX = 0;
        let startY = 0;
        let currentX = 0;
        let currentY = 0;
        let isDragging = false;
        let currentCard = null;

        const handleStart = (e) => {
            currentCard = container.querySelector('.experience-card:last-child');
            if (!currentCard) return;

            isDragging = true;
            currentCard.classList.add('dragging');
            
            const clientX = e.touches ? e.touches[0].clientX : e.clientX;
            const clientY = e.touches ? e.touches[0].clientY : e.clientY;
            
            startX = clientX;
            startY = clientY;
        };

        const handleMove = (e) => {
            if (!isDragging || !currentCard) return;
            
            e.preventDefault();
            
            const clientX = e.touches ? e.touches[0].clientX : e.clientX;
            const clientY = e.touches ? e.touches[0].clientY : e.clientY;
            
            currentX = clientX - startX;
            currentY = clientY - startY;
            
            const rotation = currentX * 0.1;
            currentCard.style.transform = `translate(${currentX}px, ${currentY}px) rotate(${rotation}deg)`;
            
            // Show swipe indicators
            this.updateSwipeIndicator(currentX);
        };

        const handleEnd = () => {
            if (!isDragging || !currentCard) return;
            
            isDragging = false;
            currentCard.classList.remove('dragging');
            
            const threshold = 100;
            
            if (Math.abs(currentX) > threshold) {
                if (currentX > 0) {
                    this.swipeRight(currentCard);
                } else {
                    this.swipeLeft(currentCard);
                }
            } else {
                // Snap back
                currentCard.style.transform = '';
            }
            
            this.hideSwipeIndicator();
            currentX = 0;
            currentY = 0;
        };

        // Mouse events
        container.addEventListener('mousedown', handleStart);
        document.addEventListener('mousemove', handleMove);
        document.addEventListener('mouseup', handleEnd);

        // Touch events
        container.addEventListener('touchstart', handleStart);
        container.addEventListener('touchmove', handleMove);
        container.addEventListener('touchend', handleEnd);
    }

    updateSwipeIndicator(deltaX) {
        const threshold = 50;
        let indicator = document.querySelector('.swipe-indicator');
        
        if (!indicator) {
            indicator = document.createElement('div');
            indicator.className = 'swipe-indicator';
            document.querySelector('.experience-card:last-child')?.appendChild(indicator);
        }

        if (Math.abs(deltaX) > threshold) {
            indicator.classList.add('show');
            if (deltaX > 0) {
                indicator.textContent = 'LIKE';
                indicator.className = 'swipe-indicator like show';
            } else {
                indicator.textContent = 'SKIP';
                indicator.className = 'swipe-indicator skip show';
            }
        } else {
            indicator.classList.remove('show');
        }
    }

    hideSwipeIndicator() {
        const indicator = document.querySelector('.swipe-indicator');
        if (indicator) {
            indicator.classList.remove('show');
        }
    }

    async loadExperiences() {
        this.isLoading = true;
        document.getElementById('loading').style.display = 'block';
        
        try {
            const response = await fetch('/api/destinations');
            this.experiences = await response.json();
            
            if (this.experiences.length === 0) {
                // Fallback to mock data if no destinations found
                this.experiences = await this.getMockExperiences();
            }
            
        } catch (error) {
            console.error('Error loading destinations:', error);
            this.experiences = await this.getMockExperiences();
        }
        
        this.isLoading = false;
        document.getElementById('loading').style.display = 'none';
    }

    async getMockExperiences() {
        // Simulate API delay
        await new Promise(resolve => setTimeout(resolve, 1000));
        
        return [
            {
                id: 1,
                city: "Petra",
                country: "Jordan",
                activities: ["Treasury (Al-Khazneh)", "Monastery (Ad Deir)", "Royal Tombs"],
                totalActivities: 15
            },
            {
                id: 2,
                city: "Dubai",
                country: "United Arab Emirates",
                activities: ["Burj Khalifa", "Dubai Mall", "Palm Jumeirah"],
                totalActivities: 42
            },
            {
                id: 3,
                city: "Abu Dhabi",
                country: "United Arab Emirates",
                activities: ["Sheikh Zayed Grand Mosque", "Ferrari World", "Louvre Abu Dhabi"],
                totalActivities: 38
            },
            {
                id: 4,
                city: "Cairo",
                country: "Egypt",
                activities: ["Great Pyramid of Giza", "Egyptian Museum", "Khan El Khalili"],
                totalActivities: 25
            },
            {
                id: 5,
                city: "Marrakech",
                country: "Morocco",
                activities: ["Jemaa el-Fnaa", "Majorelle Garden", "Bahia Palace"],
                totalActivities: 18
            }
        ];
    }

    renderCurrentCard() {
        if (this.currentIndex >= this.experiences.length) {
            this.showNoMoreCards();
            return;
        }

        const container = document.getElementById('cardsContainer');
        const experience = this.experiences[this.currentIndex];
        
        const card = this.createCard(experience);
        container.appendChild(card);
        
        // Prepare next card if available
        if (this.currentIndex + 1 < this.experiences.length) {
            const nextCard = this.createCard(this.experiences[this.currentIndex + 1]);
            nextCard.style.transform = 'scale(0.95)';
            nextCard.style.zIndex = '-1';
            container.appendChild(nextCard);
        }
    }

    createCard(destination) {
        const card = document.createElement('div');
        card.className = 'experience-card';
        
        // Set background image (placeholder for now, you can add real images later)
        const backgroundImage = getBackgroundImage(destination.city, destination.country);
        card.style.backgroundImage = `url(${backgroundImage})`;
        
        // Generate a random rating between 4.0 and 5.0
        const rating = (Math.random() * 1 + 4).toFixed(1);
        
        // Take first 3 activities and show "+X more" if there are more
        const displayActivities = destination.activities.slice(0, 3);
        const moreCount = destination.totalActivities - displayActivities.length;
        
        const activitiesHtml = displayActivities.map(activity => `
            <div class="activity-tag">${activity}</div>
        `).join('');
        
        const moreActivitiesHtml = moreCount > 0 ? 
            `<div class="more-activities">+${moreCount} more</div>` : '';
        
        // Get a short description for the destination
        const description = getDestinationDescription(destination.city, destination.country);
        
        // Show recommendation type for debugging (you can remove this in production)
        const recType = destination.recommendationType || 'UNKNOWN';
        const recTypeDisplay = recType === 'RANDOM_EXPLORATION' ? '🎲 Random' : 
                              recType === 'DISLIKE_SIMILAR' ? '🔄 Mind Change' :
                              recType === 'PREFERENCE_BASED' ? '✨ For You' : '?';
        
        card.innerHTML = `
            <div class="card-image">
                <div class="card-header">
                    <div class="country-tag">
                        <i class="fas fa-map-marker-alt"></i>
                        ${destination.country}
                    </div>
                    <div class="rating">
                        <i class="fas fa-star"></i>
                        <span>${rating}</span>
                    </div>
                </div>
                <div class="card-content">
                    <div class="city-name">${destination.city}</div>
                    <div class="city-description">${description}</div>
                    <div class="recommendation-type">${recTypeDisplay}</div>
                    <div class="activities-tags">
                        ${activitiesHtml}
                        ${moreActivitiesHtml}
                    </div>
                </div>
            </div>
        `;
        return card;
    }

    handleInfo() {
        const destination = this.experiences[this.currentIndex];
        if (destination) {
            alert(`${destination.city}, ${destination.country}\n\nTotal Activities: ${destination.totalActivities}\n\nTop 3 Activities:\n${destination.activities.slice(0, 3).map((act, i) => `${i + 1}. ${act}`).join('\n')}`);
        }
    }

    handleLike() {
        const currentCard = document.querySelector('.experience-card:last-child');
        if (currentCard) {
            this.swipeRight(currentCard);
        }
    }

    handleSkip() {
        const currentCard = document.querySelector('.experience-card:last-child');
        if (currentCard) {
            this.swipeLeft(currentCard);
        }
    }

    swipeRight(card) {
        card.classList.add('swiped-right');
        this.recordAction('like');
        setTimeout(() => {
            card.remove();
            this.nextCard();
        }, 300);
    }

    swipeLeft(card) {
        card.classList.add('swiped-left');
        this.recordAction('skip');
        setTimeout(() => {
            card.remove();
            this.nextCard();
        }, 300);
    }

    nextCard() {
        this.currentIndex++;
        this.totalSwipes++;
        
        // Remove the previous card that's behind
        const cards = document.querySelectorAll('.experience-card');
        if (cards.length > 1) {
            cards[0].remove();
        }
        
        // Load more cards if we're running low
        if (this.currentIndex >= this.experiences.length - 2) {
            this.loadMoreExperiences();
        }
        
        this.renderCurrentCard();
    }

    async loadMoreExperiences() {
        // Load more personalized experiences when running low
        try {
            const response = await fetch('/api/more-destinations');
            const newExperiences = await response.json();
            
            if (newExperiences.length > 0) {
                this.experiences = this.experiences.concat(newExperiences);
                console.log(`Loaded ${newExperiences.length} more personalized destinations`);
            }
        } catch (error) {
            console.error('Error loading more experiences:', error);
        }
    }

    async recordAction(action) {
        const destination = this.experiences[this.currentIndex];
        console.log(`${action.toUpperCase()}: ${destination.city}, ${destination.country} (${destination.totalActivities} activities)`);
        
        // Send to backend API with personalization
        try {
            const response = await fetch('/api/user-actions', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    destinationId: destination.id,
                    city: destination.city,
                    country: destination.country,
                    action: action,
                    timestamp: new Date().toISOString()
                })
            });
            
            const result = await response.json();
            if (result.userId) {
                this.userId = result.userId;
            }
            
            // Show feedback message
            this.showActionFeedback(action, destination);
            
        } catch (error) {
            console.error('Error recording action:', error);
        }
    }

    showActionFeedback(action, destination) {
        // Show brief feedback to user
        const message = action === 'like' ? 
            `❤️ Liked ${destination.city}! We'll find similar places.` : 
            `⚡ Skipped ${destination.city}. Learning your preferences...`;
        
        const feedbackElement = document.getElementById('feedbackMessage');
        const feedbackText = document.getElementById('feedbackText');
        
        feedbackText.textContent = message;
        feedbackElement.style.display = 'block';
        
        // Hide after 3 seconds
        setTimeout(() => {
            feedbackElement.style.display = 'none';
        }, 3000);
    }

    showNoMoreCards() {
        document.getElementById('noMoreCards').style.display = 'block';
    }
}

// Helper functions
function getBackgroundImage(city, country) {
    // You can replace these with real images from your server or use a service like Unsplash
    const imageMapping = {
        'Petra': 'https://images.unsplash.com/photo-1539650116574-75c0c6d73c6f?ixlib=rb-4.0.3&auto=format&fit=crop&w=800&q=80',
        'Dubai': 'https://images.unsplash.com/photo-1512453979798-5ea266f8880c?ixlib=rb-4.0.3&auto=format&fit=crop&w=800&q=80',
        'Abu Dhabi': 'https://images.unsplash.com/photo-1512632578888-169bbbc64f33?ixlib=rb-4.0.3&auto=format&fit=crop&w=800&q=80',
        'Cairo': 'https://images.unsplash.com/photo-1539650116574-75c0c6d73c6f?ixlib=rb-4.0.3&auto=format&fit=crop&w=800&q=80',
        'Marrakech': 'https://images.unsplash.com/photo-1489749798305-4fea3ae436d3?ixlib=rb-4.0.3&auto=format&fit=crop&w=800&q=80',
        'Abha': 'https://images.unsplash.com/photo-1578662996442-48f60103fc96?ixlib=rb-4.0.3&auto=format&fit=crop&w=800&q=80'
    };
    
    // Return specific image if available, otherwise use a default based on country
    if (imageMapping[city]) {
        return imageMapping[city];
    }
    
    // Default images by country
    const countryDefaults = {
        'Jordan': 'https://images.unsplash.com/photo-1539650116574-75c0c6d73c6f?ixlib=rb-4.0.3&auto=format&fit=crop&w=800&q=80',
        'United Arab Emirates': 'https://images.unsplash.com/photo-1512453979798-5ea266f8880c?ixlib=rb-4.0.3&auto=format&fit=crop&w=800&q=80',
        'Saudi Arabia': 'https://images.unsplash.com/photo-1578662996442-48f60103fc96?ixlib=rb-4.0.3&auto=format&fit=crop&w=800&q=80',
        'Egypt': 'https://images.unsplash.com/photo-1539650116574-75c0c6d73c6f?ixlib=rb-4.0.3&auto=format&fit=crop&w=800&q=80',
        'Morocco': 'https://images.unsplash.com/photo-1489749798305-4fea3ae436d3?ixlib=rb-4.0.3&auto=format&fit=crop&w=800&q=80'
    };
    
    return countryDefaults[country] || 'https://images.unsplash.com/photo-1488646953014-85cb44e25828?ixlib=rb-4.0.3&auto=format&fit=crop&w=800&q=80';
}

function getDestinationDescription(city, country) {
    const descriptions = {
        'Petra': 'Ancient city carved into rose-red cliffs, one of the New Seven Wonders of the World.',
        'Dubai': 'A dazzling metropolis where modern luxury meets traditional Arabian culture.',
        'Abu Dhabi': 'Capital of the UAE, home to stunning architecture and cultural landmarks.',
        'Cairo': 'The city of a thousand minarets, gateway to ancient Egyptian wonders.',
        'Marrakech': 'The Red City, a vibrant maze of souks, palaces, and gardens.',
        'Abha': 'Mountain paradise in Saudi Arabia with cool climate and stunning views.',
        'Amman': 'Ancient city with Roman ruins and vibrant modern culture.',
        'Casablanca': 'Morocco\'s economic capital with beautiful Atlantic coastline.',
        'Riyadh': 'Modern capital city showcasing Saudi Arabia\'s rapid development.'
    };
    
    return descriptions[city] || `Discover the beauty and culture of ${city}, ${country}.`;
}

// Initialize the app when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    new TabaaniApp();
});
