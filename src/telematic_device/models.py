
from enum import Enum
from datetime import datetime
from dataclasses import dataclass, field


class Status(Enum):
    ACTIVE = 1
    DEACTIVATED = 2


@dataclass(frozen=True)
class Coordinate:
    latitude: float
    longitude: float

    def __post_init__(self):
        if not isinstance(self.latitude, (int, float)) or not isinstance(self.longitude, (int, float)) or isinstance(self.longitude, bool) or isinstance(self.latitude, bool):
            raise TypeError("not a number")
        
        if not -90 <= self.latitude <= 90:
            raise ValueError("latitude must be between -90 and 90")

        if not -180 <= self.longitude <= 180:
            raise ValueError("longitude must be between -180 and 180")


@dataclass
class Device:
    device_id: int
    model: str
    registered_at: datetime
    status: Status = Status.ACTIVE

    def __post_init__(self):
        if isinstance(self.status, int) and not isinstance(self.status, bool):
            try:
                self.status = Status(self.status)
            # detailed error
            except ValueError as exc:
                raise ValueError("invalid device status") from exc

        if not isinstance(self.status, Status):
            raise TypeError("status must be a status value")

        if not isinstance(self.device_id, int) or isinstance(self.device_id, bool):
            raise TypeError("device_id must be an integer")

        if self.device_id <= 0:
            raise ValueError("device id must be positive")

        if not isinstance(self.registered_at, datetime):
            raise TypeError("registered at must be datetime")

        if not isinstance(self.model, str) or not self.model.strip():
            raise ValueError("model must be a non-empty string")


@dataclass
class Vehicle:
    vehicle_id: int
    serial_number: str
    vin_code: str
    # % tank filled
    tank_fill: int
    timestamp: datetime
    coordinates: Coordinate
    # km
    mileage: float
    ignition: bool

    def __post_init__(self):
        if not isinstance(self.vehicle_id, int) or isinstance(self.vehicle_id, bool):
            raise TypeError("vehicle_id must be an integer")

        if self.vehicle_id <= 0:
            raise ValueError("vehicle_id must be positive")

        if not isinstance(self.serial_number, str):
            raise TypeError("serial number has to be a string")
        elif len(self.serial_number.strip()) == 0:
            raise ValueError("serial number cannot be an empty string")

        if not isinstance(self.vin_code, str):
            raise TypeError("VIN code has to be a string")
        elif len(self.vin_code) != 17:
            raise ValueError("VIN code must be 17 characters length")

        if not isinstance(self.coordinates, Coordinate):
            raise TypeError("coordinates must be a Coordinate object")

        if not isinstance(self.tank_fill, int) or isinstance(self.tank_fill, bool):
            raise TypeError("tank fill must be an integer")
        elif not 0 <= self.tank_fill <= 100:
            raise ValueError("tank fill must be between 0 and 100")

        if not isinstance(self.mileage, (int, float)):
            raise TypeError("mileage must be a float")
        elif self.mileage < 0:
            raise ValueError("mileage cannot be negative")

        if not isinstance(self.ignition, bool):
            raise TypeError("ignition must be bool")

        if not isinstance(self.timestamp, datetime):
            raise TypeError("timestamp must be datetime")


@dataclass
class Telemetry:
    speed: int
    coordinates_gps: Coordinate
    # temp of env
    temp: int
    battery: int
    time_measurement: datetime
    device: Device

    def __post_init__(self):
        if not isinstance(self.speed, int) or isinstance(self.speed, bool):
            raise TypeError("speed must be an integer")
        elif self.speed < 0:
            raise ValueError("speed cannot be negative")

        if not isinstance(self.coordinates_gps, Coordinate):
            raise TypeError("coordinates_gps must be a Coordinate object")

        if not isinstance(self.temp, int) or isinstance(self.temp, bool):
            raise TypeError("temperature has to be an integer")
        # approximate standart
        elif self.temp < -40 or self.temp > 85:
            raise ValueError("the temperature has to be between -40 and 85 degrees inclusive")

        if not isinstance(self.battery, int) or isinstance(self.battery, bool):
            raise TypeError("battery has to be an integer")
        elif not 0 <= self.battery <= 100:
            raise ValueError("battery must be between 0 and 100")

        if not isinstance(self.time_measurement, datetime):
            raise TypeError("time_measurement must be datetime")

        if not isinstance(self.device, Device):
            raise TypeError("device must be a Device object")


@dataclass
class DeviceInstallation:
    device: Device
    vehicle: Vehicle
    installed_at: datetime
    removed_at: datetime | None = None

    def __post_init__(self):
        if not isinstance(self.device, Device):
            raise TypeError("device must be a Device object")
        
        if not isinstance(self.vehicle, Vehicle):
            raise TypeError("vehicle must be a Vehicle object")
        
        if not isinstance(self.installed_at, datetime):
            raise TypeError("the installation date has to be a datetime")

        if self.removed_at is not None:
            if not isinstance(self.removed_at, datetime):
                raise TypeError("the removed date has to be a datetime")
        
        if self.removed_at is not None and self.removed_at < self.installed_at:
            raise ValueError("the device has not been installed yet")


@dataclass
class InstallationManager:
    installations: list[DeviceInstallation] = field(default_factory=list)

    def get_active_installation(self, device):
        if isinstance(device, Device):
            for installation in self.installations:
                if (installation.device.device_id == device.device_id
                        and installation.removed_at is None):
                    return installation
        else:
            raise TypeError("the device has to be a class of Device")

        return None

    def get_history(self, device):
        if isinstance(device, Device):
            return [
                installation
                for installation in self.installations
                if installation.device.device_id == device.device_id
            ]
        else:
            raise TypeError("the device has to be a class of Device")
        
    def install(self, device, vehicle, installed_at):
        installation = self.get_active_installation(device)

        if installation is not None:
            raise ValueError("device is already installed")
        
        if device.status == Status.DEACTIVATED:
            raise ValueError("the device cannot be installed as it has not been activated yet")
        
        for installed in self.installations:
            if vehicle.vehicle_id == installed.vehicle.vehicle_id and installed.removed_at is None:
                raise ValueError("vehicle can have only one device")

        installation = DeviceInstallation(
            device=device,
            vehicle=vehicle,
            installed_at=installed_at,
            removed_at=None
        )

        self.installations.append(installation)

        return installation

    def remove(self, device, removed_at):

        installation = self.get_active_installation(device)

        if installation is None:
            raise ValueError("device is not currently installed")

        if isinstance(removed_at, datetime):
            if removed_at < installation.installed_at:
                raise ValueError("removal time cannot precede installation")
        else:
            raise ValueError("removed_at must be a datetime")

        installation.removed_at = removed_at

        return installation
