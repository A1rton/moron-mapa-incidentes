FROM php:8.3-apache
RUN apt-get update \
    && apt-get install -y --no-install-recommends libcurl4-openssl-dev libonig-dev \
    && docker-php-ext-install pdo_mysql curl mbstring \
    && rm -rf /var/lib/apt/lists/*
ENV MORON_APP_ENV=production
COPY index.php styles.css /var/www/html/
COPY js/ /var/www/html/js/
COPY data/ /var/www/html/data/
COPY api/ /var/www/html/api/
COPY backend/config.php backend/database.php backend/paths.php backend/security.php backend/incident_helpers.php /var/www/html/backend/
COPY deploy/demo-readonly.conf /etc/apache2/conf-available/moron-demo.conf
RUN a2enconf moron-demo
EXPOSE 80
